import logging
import zipfile
import io
import re
from typing import List, Dict, Any, Generator
from fastkml import kml
from shapely.geometry import mapping

logger = logging.getLogger(__name__)

def clean_kml_coordinates(kml_data: bytes) -> bytes:
    """
    Cleans malformed coordinate strings in KML data.
    """
    def _clean_match(match):
        # Strip leading/trailing commas and whitespace from the coordinates content
        content = match.group(1).strip(b', \n\r\t')
        # Replace multiple commas or internal spaces around commas
        content = re.sub(b',\s*,', b',', content)
        return b'<coordinates>' + content + b'</coordinates>'

    # Handle old Google Earth namespace
    if b'http://earth.google.com/kml/2.0' in kml_data:
        kml_data = kml_data.replace(b'http://earth.google.com/kml/2.0', b'http://www.opengis.net/kml/2.2')
        
    return re.sub(b'<coordinates>(.*?)</coordinates>', _clean_match, kml_data, flags=re.DOTALL)

def parse_kml(file_content: bytes, is_kmz: bool = False) -> List[Dict[str, Any]]:
    """
    Parses KML/KMZ file content and returns a list of features with GeoJSON geometry and properties.
    """
    try:
        if is_kmz:
            kml_data = _extract_kml_from_kmz(file_content)
        else:
            kml_data = file_content

        kml_data = clean_kml_coordinates(kml_data)
        k = kml.KML.from_string(kml_data)
        
        features = list(_extract_features_recursive(k))
        logger.info(f"Successfully extracted {len(features)} features")
        return features
        
    except Exception as e:
        logger.error(f"KML parsing failed: {e}", exc_info=True)
        raise ValueError(f"Failed to parse geospatial data: {str(e)}")

def _extract_kml_from_kmz(file_content: bytes) -> bytes:
    """Extracts the first .kml file found in a KMZ archive."""
    with zipfile.ZipFile(io.BytesIO(file_content)) as z:
        kml_filename = next((name for name in z.namelist() if name.endswith('.kml')), None)
        if not kml_filename:
            raise ValueError("No .kml metadata found in KMZ archive")
        return z.read(kml_filename)

def _extract_features_recursive(node: Any) -> Generator[Dict[str, Any], None, None]:
    """
    Recursively traverses KML nodes to find and yield valid features.
    """
    # Recurse into containers (KML, Document, Folder)
    if hasattr(node, 'features'):
        for feature in node.features:
            yield from _extract_features_recursive(feature)
            
    # Process Placemarks
    elif isinstance(node, kml.Placemark):
        feature_data = _process_placemark(node)
        if feature_data:
            yield feature_data

def _process_placemark(node: kml.Placemark) -> Dict[str, Any]:
    """Extracts geometry and properties from a single Placemark."""
    try:
        if not node.geometry:
            return None

        return {
            'name': node.name or 'Unnamed Feature',
            'description': node.description or '',
            'geometry': mapping(node.geometry),
            'properties': {
                'name': node.name,
                'description': node.description,
            }
        }
    except Exception as e:
        logger.warning(f"Skipping invalid placemark '{node.name}': {e}")
        return None
