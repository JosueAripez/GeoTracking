# tracker/views.py
from rest_framework import viewsets, status
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Device, Geofence, Location, Alert
from .serializers import DeviceSerializer, GeofenceSerializer, LocationSerializer, AlertSerializer
from .utils import is_inside_geofence
from django.shortcuts import render
from django.conf import settings
import os, json
from django.utils.dateparse import parse_datetime
from django.utils import timezone

# Página principal (mapa)
def index(request):
    return render(request, 'tracker/index.html', {})

# ViewSets CRUD
class DeviceViewSet(viewsets.ModelViewSet):
    queryset = Device.objects.all()
    serializer_class = DeviceSerializer

class GeofenceViewSet(viewsets.ModelViewSet):
    queryset = Geofence.objects.all()
    serializer_class = GeofenceSerializer

class AlertViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Alert.objects.all().order_by('-created_at')
    serializer_class = AlertSerializer

# Endpoint para recibir ubicaciones desde Postman
class LocationCreateView(APIView):
    """
    POST JSON esperado:
    {
      "device_identifier": "device123",
      "device_name": "Mi Telefono",
      "latitude": 19.4326,
      "longitude": -99.1332,
      "timestamp": "2025-10-13T08:00:00Z"  # optional
    }
    """
    def post(self, request):
        data = request.data
        device_identifier = data.get('device_identifier')
        device_name = data.get('device_name', 'Sin nombre')
        lat = data.get('latitude')
        lon = data.get('longitude')
        timestamp = data.get('timestamp')

        if None in (device_identifier, lat, lon):
            return Response({"error":"Faltan campos: device_identifier, latitude, longitude"}, status=status.HTTP_400_BAD_REQUEST)

        # obtener o crear device
        device, _ = Device.objects.get_or_create(identifier=device_identifier, defaults={'name': device_name})

        # parse timestamp
        try:
            ts = parse_datetime(timestamp) if timestamp else None
            if ts is None:
                ts = timezone.now()
        except Exception:
            ts = timezone.now()

        # crear Location
        loc = Location.objects.create(device=device, latitude=float(lat), longitude=float(lon), timestamp=ts)

        # chequear geocercas
        geofences = Geofence.objects.all()
        inside_any = False
        checks = []
        for gf in geofences:
            inside, dist = is_inside_geofence(float(lat), float(lon), gf)
            checks.append({'geofence': gf.name, 'inside': inside, 'distance_m': dist, 'radius_m': gf.radius_m})
            if inside:
                inside_any = True

        alerts_created = []
        if not inside_any and geofences.exists():
            msg = f"Ubicación fuera de geocercas: ({lat},{lon})"
            alert = Alert.objects.create(location=loc, geofence=None, message=msg)
            alerts_created.append(AlertSerializer(alert).data)

        # guardar registro en archivo (JSON Lines)
        try:
            export_dir = os.path.join(settings.BASE_DIR, 'exports')
            os.makedirs(export_dir, exist_ok=True)
            file_path = os.path.join(export_dir, 'locations_log.json')
            record = {
                'device_identifier': device_identifier,
                'device_name': device_name,
                'latitude': float(lat),
                'longitude': float(lon),
                'timestamp': ts.isoformat(),
                'inside_any_geofence': inside_any,
                'checks': checks
            }
            with open(file_path, 'a', encoding='utf-8') as f:
                f.write(json.dumps(record, ensure_ascii=False) + '\n')
            file_error = None
        except Exception as e:
            file_error = str(e)

        return Response({
            'location': LocationSerializer(loc).data,
            'inside_any_geofence': inside_any,
            'checks': checks,
            'alerts_created': alerts_created,
            'file_error': file_error
        }, status=status.HTTP_201_CREATED)

# Endpoint para obtener última ubicación (para el mapa)
class LastLocationView(APIView):
    def get(self, request):
        loc = Location.objects.order_by('-received_at').first()
        if not loc:
            return Response({'detail':'No hay ubicaciones aún'}, status=status.HTTP_404_NOT_FOUND)
        return Response(LocationSerializer(loc).data)
