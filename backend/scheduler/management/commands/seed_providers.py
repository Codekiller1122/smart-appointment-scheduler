from django.core.management.base import BaseCommand
from scheduler.models import Provider, Availability
import datetime
class Command(BaseCommand):
    help = 'Seed sample providers and availability'
    def handle(self, *args, **options):
        p, _ = Provider.objects.get_or_create(name='Dr. Alice Smith', defaults={'phone':'','email':'alice@example.com'})
        p2, _ = Provider.objects.get_or_create(name='Dr. Bob Jones', defaults={'phone':'','email':'bob@example.com'})
        # create weekday availabilities (0=Monday..6=Sunday)
        Availability.objects.get_or_create(provider=p, weekday=0, start_time=datetime.time(9,0), end_time=datetime.time(12,0))
        Availability.objects.get_or_create(provider=p, weekday=2, start_time=datetime.time(13,0), end_time=datetime.time(17,0))
        Availability.objects.get_or_create(provider=p2, weekday=1, start_time=datetime.time(10,0), end_time=datetime.time(15,0))
        self.stdout.write(self.style.SUCCESS('Seeded providers and availability.'))
