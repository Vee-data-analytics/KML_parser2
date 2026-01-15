import logging
import os
from django.db import transaction
from shapely.geometry import shape
from shapely.strtree import STRtree
from .models import KMLUpload, FieldArea, Duplicate
from .parsers import parse_kml

logger = logging.getLogger(__name__)

def process_kml_upload(upload: KMLUpload):
    """
    Handles the end-to-end processing of a KML upload.
    """
    try:
        # Ensure file name is set
        if not upload.file_name and upload.file:
            upload.file_name = os.path.basename(upload.file.name)
            upload.save(update_fields=['file_name'])

        # Read and parse content
        upload.file.seek(0)
        content = upload.file.read()
        is_kmz = upload.file.name.lower().endswith('.kmz')
        
        features = parse_kml(content, is_kmz=is_kmz)
        
        if not features:
            logger.warning(f"No features found in upload {upload.id}")
            _finalize_upload(upload, 'completed')
            return

        # Atomic batch creation
        with transaction.atomic():
            area_objs = [
                FieldArea(
                    name=feat.get('name', 'Unnamed Feature'),
                    description=feat.get('description', ''),
                    geom=feat.get('geometry', {}),
                    properties=feat.get('properties', {}),
                    upload=upload
                ) for feat in features
            ]
            FieldArea.objects.bulk_create(area_objs, batch_size=1000)
            
            # Run detection on the newly created areas
            newly_created = FieldArea.objects.filter(upload=upload)
            detect_duplicates(newly_created)

        _finalize_upload(upload, 'completed')

    except Exception as e:
        logger.error(f"Failed to process upload {upload.id}: {e}", exc_info=True)
        _finalize_upload(upload, 'failed', str(e))

def detect_duplicates(new_areas):
    """
    Compares new areas against existing ones using spatial indexing.
    """
    # Exclude current batch from existing areas
    existing_q = FieldArea.objects.exclude(id__in=[a.id for a in new_areas])
    
    # Map database objects to shapely shapes for index building
    existing_map = []
    shapes = []
    
    for area in existing_q:
        try:
            s = _to_valid_shape(area.geom)
            if s:
                shapes.append(s)
                existing_map.append(area)
        except Exception:
            continue

    if not shapes:
        return

    tree = STRtree(shapes)
    
    for new_area in new_areas:
        try:
            new_shape = _to_valid_shape(new_area.geom)
            if not new_shape:
                continue

            # Performance: Narrow candidates with STRtree
            candidates = tree.query(new_shape, predicate='intersects')
            
            for idx in candidates:
                _process_potential_duplicate(new_area, new_shape, existing_map[idx], shapes[idx])
                
        except Exception as e:
            logger.warning(f"Duplicate detection error for area {new_area.id}: {e}")

def _to_valid_shape(geom_data):
    """Converts GeoJSON-like dict to a valid Shapely shape, fixing invalidities if possible."""
    try:
        s = shape(geom_data)
        return s if s.is_valid else s.buffer(0)
    except Exception:
        return None

def _process_potential_duplicate(new_area, new_shape, existing_area, existing_shape):
    """Calculates overlap and creates a Duplicate record if threshold met."""
    if new_shape.area > 0:
        intersection = new_shape.intersection(existing_shape).area
        overlap_pct = (intersection / new_shape.area) * 100
    else:
        # For points/lines, any intersection is considered 100% overlap
        overlap_pct = 100.0

    if overlap_pct > 0.1:
        Duplicate.objects.get_or_create(
            new_area=new_area,
            existing_area=existing_area,
            defaults={'overlap_percentage': round(overlap_pct, 2), 'status': 'pending'}
        )

def _finalize_upload(upload, status, error=None):
    """Updates the final state of an upload."""
    upload.status = status
    if error:
        upload.error_message = error
    upload.save(update_fields=['status', 'error_message'])
