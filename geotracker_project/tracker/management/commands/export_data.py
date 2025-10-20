# tracker/management/commands/export_data.py
from django.core.management.base import BaseCommand
from tracker.models import Geofence, Location
import json, os
from django.conf import settings

class Command(BaseCommand):
    help = 'Export geofences and locations to exports/ folder'

    def handle(self, *args, **options):
        export_dir = os.path.join(settings.BASE_DIR, 'exports')
        os.makedirs(export_dir, exist_ok=True)

        geofences = list(Geofence.objects.all().values())
        locations = list(Location.objects.all().values())

        with open(os.path.join(export_dir, 'geofences_export.json'), 'w', encoding='utf-8') as f:
            json.dump(geofences, f, ensure_ascii=False, indent=2)

        with open(os.path.join(export_dir, 'locations_export.json'), 'w', encoding='utf-8') as f:
            json.dump(locations, f, ensure_ascii=False, indent=2)

        self.stdout.write(self.style.SUCCESS(f'Exported {len(geofences)} geofences and {len(locations)} locations to {export_dir}'))
