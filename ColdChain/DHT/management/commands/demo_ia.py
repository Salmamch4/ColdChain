from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from DHT.models import Dht11
from DHT.services import traiter_mesure


class Command(BaseCommand):
    help = "Simulation : porte ouverte, la température monte vite à la fin"

    def handle(self, *args, **options):
        maintenant = timezone.now()
        for i in range(21):
            m = Dht11.objects.create(temperature=round(4.5 + max(0, i - 15) * 0.62, 2), humidity=60)
            m.date = maintenant - timedelta(minutes=20 - i)
            Dht11.objects.filter(pk=m.pk).update(date=m.date)
        traiter_mesure(m)
        self.stdout.write("Simulation ajoutée (dernière mesure : 7.6 °C)")
