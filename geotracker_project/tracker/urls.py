# tracker/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DeviceViewSet, GeofenceViewSet, AlertViewSet, LocationCreateView, LastLocationView, index

router = DefaultRouter()
router.register(r'devices', DeviceViewSet)
router.register(r'geofences', GeofenceViewSet)
router.register(r'alerts', AlertViewSet, basename='alerts')

urlpatterns = [
    path('', index, name='index'),
    path('api/', include(router.urls)),
    path('api/locations/', LocationCreateView.as_view(), name='locations-create'),
    path('api/locations/last/', LastLocationView.as_view(), name='locations-last'),
]
