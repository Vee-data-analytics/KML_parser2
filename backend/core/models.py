from django.db import models
from django.utils import timezone

class Participant(models.Model):
    name = models.CharField(max_length=100, verbose_name="Full Name")
    role = models.CharField(max_length=50, blank=True, verbose_name="Job Role")
    email = models.EmailField(blank=True, verbose_name="Email Address")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Joined Date")

    class Meta:
        verbose_name = "Participant"
        verbose_name_plural = "Participants"
        ordering = ['name']

    def __str__(self):
        return self.name

class KMLUpload(models.Model):
    STATUS_CHOICES = [
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    file = models.FileField(upload_to='kml_uploads/', verbose_name="KML/KMZ File")
    file_name = models.CharField(max_length=255, blank=True, verbose_name="Original Filename")
    uploaded_by_name = models.CharField(max_length=100, help_text="Name of uploader if not a system user", verbose_name="Uploaded By")
    project_name = models.CharField(max_length=100, blank=True, verbose_name="Associated Project")
    region = models.CharField(max_length=100, blank=True, verbose_name="Geographic Region")
    uploaded_at = models.DateTimeField(default=timezone.now, verbose_name="Upload Timestamp")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='processing', verbose_name="Upload Status")
    error_message = models.TextField(blank=True, verbose_name="Error Trace")
    
    class Meta:
        verbose_name = "KML Upload"
        verbose_name_plural = "KML Uploads"
        ordering = ['-uploaded_at']

    def __str__(self):
        return self.file_name or f"Upload {self.id}"

class FieldArea(models.Model):
    name = models.CharField(max_length=255, verbose_name="Area Name")
    description = models.TextField(blank=True, verbose_name="Description")
    upload = models.ForeignKey(KMLUpload, on_delete=models.CASCADE, related_name='features', verbose_name="Source Upload")
    geom = models.JSONField(default=dict, verbose_name="Geometry (GeoJSON)") 
    properties = models.JSONField(default=dict, blank=True, verbose_name="Extended Properties")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Creation Date")

    class Meta:
        verbose_name = "Field Area"
        verbose_name_plural = "Field Areas"
        ordering = ['-created_at']

    def __str__(self):
        return self.name

class Duplicate(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('reviewed', 'Reviewed'),
        ('dismissed', 'Dismissed'),
    ]

    new_area = models.ForeignKey(FieldArea, on_delete=models.CASCADE, related_name='duplicates_found', verbose_name="New Coverage Area")
    existing_area = models.ForeignKey(FieldArea, on_delete=models.CASCADE, related_name='duplicates_of', verbose_name="Existing Coverage Area")
    overlap_percentage = models.FloatField(help_text="Percentage of new_area covered by existing_area", verbose_name="Overlap (%)")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="Review Status")
    detected_at = models.DateTimeField(auto_now_add=True, verbose_name="Detection Date")

    class Meta:
        verbose_name = "Area Duplicate"
        verbose_name_plural = "Area Duplicates"
        ordering = ['-overlap_percentage']

    def __str__(self):
        return f"Duplicate: {self.new_area.name} vs {self.existing_area.name}"
