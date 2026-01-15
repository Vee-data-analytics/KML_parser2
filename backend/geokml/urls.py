from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter
from core.views import (
    KMLUploadViewSet, FieldAreaViewSet, 
    DuplicateViewSet, DashboardStatsView
)

router = DefaultRouter()
router.register(r'uploads', KMLUploadViewSet)
router.register(r'features', FieldAreaViewSet)
router.register(r'duplicates', DuplicateViewSet)
router.register(r'stats', DashboardStatsView, basename='stats')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
