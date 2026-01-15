from .services import process_kml_upload
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.parsers import MultiPartParser, FormParser
from django.utils import timezone
from django.db.models import Count, Max
from .models import KMLUpload, FieldArea, Duplicate, Participant
from .serializers import (
    KMLUploadSerializer, FieldAreaSerializer,
    DuplicateSerializer, ParticipantSerializer
)
from .parsers import parse_kml
import logging
import csv
from django.http import HttpResponse
from shapely.geometry import shape
from shapely.errors import ShapelyError
from shapely.strtree import STRtree
from django.db import transaction

logger = logging.getLogger(__name__)


class KMLUploadViewSet(viewsets.ModelViewSet):
    """
    Handles KML/KMZ file uploads and initiates background processing.
    """
    queryset = KMLUpload.objects.all().order_by('-uploaded_at')
    serializer_class = KMLUploadSerializer
    parser_classes = (MultiPartParser, FormParser)

    def perform_create(self, serializer: KMLUploadSerializer):
        """
        Saves the upload record and triggers the processing service.
        """
        upload = serializer.save(status='processing')

        # In a production app, this would be a Celery task
        # For now, we process synchronously but delegate to the service layer
        process_kml_upload(upload)


class FieldAreaViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing and exporting geographic coverage areas.
    """
    queryset = FieldArea.objects.select_related(
        'upload').all().order_by('-created_at')
    serializer_class = FieldAreaSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        participant = self.request.query_params.get('participant')
        project = self.request.query_params.get('project')

        if participant:
            qs = qs.filter(upload__uploaded_by_name=participant)
        if project:
            qs = qs.filter(upload__project_name=project)

        return qs

    @action(detail=False, methods=['get'])
    def geojson(self, request):
        """
        Export all filtered features in a standard GeoJSON FeatureCollection format.
        """
        qs = self.get_queryset()
        features = [{
            "type": "Feature",
            "geometry": area.geom,
            "properties": {
                "id": area.id,
                "name": area.name,
                "project": area.upload.project_name,
                "uploaded_by": area.upload.uploaded_by_name,
                "upload_date": area.upload.uploaded_at.isoformat()
            }
        } for area in qs]

        return Response({
            "type": "FeatureCollection",
            "features": features
        })

    @action(detail=False, methods=['get'])
    def export_csv(self, request):
        """
        Generate and download a CSV report of all field areas.
        """
        qs = self.get_queryset()
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="geokml_export.csv"'

        writer = csv.writer(response)
        writer.writerow(['ID', 'Name', 'Project', 'Region',
                        'Uploader', 'Date', 'Type'])

        for area in qs:
            writer.writerow([
                area.id, area.name, area.upload.project_name,
                area.upload.region, area.upload.uploaded_by_name,
                area.upload.uploaded_at.strftime('%Y-%m-%d'),
                area.geom.get('type', 'Unknown') if isinstance(
                    area.geom, dict) and area.geom else 'Unknown'
            ])

        return response

    @action(detail=False, methods=['get'])
    def report_summary(self, request):
        """
        Export a detailed summary of projects, coordinators, and coverage stats.
        """
        qs = self.get_queryset()

        # Aggregate stats
        project_stats = qs.values('upload__project_name').annotate(
            area_count=Count('id'),
            latest_upload=Max('upload__uploaded_at')
        )

        coordinator_stats = qs.values('upload__uploaded_by_name').annotate(
            area_count=Count('id')
        )

        response_data = {
            "generated_at": timezone.now().isoformat(),
            "total_areas": qs.count(),
            "projects": [
                {
                    "name": p['upload__project_name'],
                    "count": p['area_count'],
                    "latest": p['latest_upload'].isoformat() if p['latest_upload'] else None
                } for p in project_stats
            ],
            "coordinators": [
                {
                    "name": c['upload__uploaded_by_name'],
                    "count": c['area_count']
                } for c in coordinator_stats
            ]
        }

        return Response(response_data)


class DuplicateViewSet(viewsets.ModelViewSet):
    """
    API for managing spatial duplicates and their review status.
    """
    queryset = Duplicate.objects.select_related(
        'new_area', 'existing_area').all()
    serializer_class = DuplicateSerializer
    http_method_names = ['get', 'patch', 'head', 'options']


class DashboardStatsView(viewsets.ViewSet):
    """
    Aggregate statistics for the dashboard analytics.
    """

    def list(self, request):
        uploads = KMLUpload.objects.all()

        # Breakdown by Project
        project_data = KMLUpload.objects.values('project_name').annotate(
            count=Count('features'),
            latest=Max('uploaded_at')
        ).order_by('-count')

        # Breakdown by Coordinator
        coordinator_data = KMLUpload.objects.values('uploaded_by_name').annotate(
            count=Count('features')
        ).order_by('-count')

        return Response({
            "total_features": FieldArea.objects.count(),
            "active_projects": project_data.count(),
            "pending_duplicates": Duplicate.objects.filter(status='pending').count(),
            "field_coordinators": coordinator_data.count(),
            "project_breakdown": [{"name": p['project_name'], "count": p['count'], "latest": p['latest']} for p in project_data],
            "coordinator_breakdown": [{"name": c['uploaded_by_name'], "count": c['count']} for c in coordinator_data]
        })
