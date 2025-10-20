# tracker/management/commands/import_geofences.py
from django.core.management.base import BaseCommand
from tracker.models import Geofence
import json, os
from django.conf import settings

class Command(BaseCommand):
    help = 'Import geofences from exports/geofences_import.json'

    def handle(self, *args, **options):
        path = os.path.join(settings.BASE_DIR, 'exports', 'geofences_import.json')
        if not os.path.exists(path):
            self.stdout.write(self.style.ERROR(f'No existe {path}'))
            return

        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        count = 0
        for item in data:
            Geofence.objects.update_or_create(
                name=item.get('name'),
                defaults={
                    'center_lat': item.get('center_lat'),
                    'center_lon': item.get('center_lon'),
                    'radius_m': item.get('radius_m'),
                }
            )
            count += 1

        self.stdout.write(self.style.SUCCESS(f'Importadas/actualizadas {count} geofences'))
