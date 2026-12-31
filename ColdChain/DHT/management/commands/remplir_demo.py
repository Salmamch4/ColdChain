import math
import random
import shutil
from datetime import timedelta
from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone
from DHT.models import Dht11, Incident


class Command(BaseCommand):
    help = "Remplit la base avec 8 jours de données SIMULÉES"

    def handle(self, *args, **options):
        if input("Les mesures et incidents actuels seront remplacés. Continuer ? (oui/non) ") != "oui":
            return
        maintenant = timezone.now().replace(microsecond=0)
        shutil.copy(settings.DATABASES["default"]["NAME"],
                    settings.BASE_DIR / f"db_sauvegarde_{maintenant:%Y%m%d_%H%M%S}.sqlite3")
        Dht11.objects.all().delete()
        Incident.objects.all().delete()
        random.seed(5)

        total = 8 * 24 * 60
        # (minutes avant maintenant, durée, pic de température)
        pannes = [(10300, 35, 11.5), (8200, 20, 9.4), (6100, 45, 12.8),
                  (4000, 15, 0.8), (1300, 30, 10.6), (240, 18, 9.7)]
        mesures = []
        for avant in range(total, -1, -1):
            t = 5 + 1.2 * math.sin(avant / 25) + random.uniform(-0.15, 0.15)
            h = 58 + 4 * math.sin(avant / 90) + random.uniform(-1, 1)
            for debut, duree, pic in pannes:
                ecoule = debut - avant
                if 0 <= ecoule < duree:
                    t += (pic - t) * math.sin(math.pi * (ecoule + 0.5) / duree) ** 0.5
                    h += 10
            if avant <= 20:  # porte ouverte à la fin : la prédiction doit alerter
                t = 4.5 + max(0, 5 - avant) * 0.62
            mesures.append(Dht11(temperature=round(t, 2), humidity=round(h, 1),
                                 date=maintenant - timedelta(minutes=avant)))

        champ = Dht11._meta.get_field("date")
        champ.auto_now_add = False  # pour garder les dates passées
        try:
            Dht11.objects.bulk_create(mesures, batch_size=500)
        finally:
            champ.auto_now_add = True

        incident, numero = None, 0
        for m in mesures:
            t = m.temperature
            if t < 2 or t > 8:
                if incident is None:
                    incident = Incident(debut=m.date, temperature_min=t, temperature_max=t)
                incident.temperature_min = min(incident.temperature_min, t)
                incident.temperature_max = max(incident.temperature_max, t)
            elif incident:
                numero += 1
                # les anciens incidents sont acquittés, les 2 derniers restent à traiter
                if numero <= 4:
                    incident.ack1 = incident.ack2 = incident.ack3 = True
                    incident.message1 = "Porte mal fermée, corrigé"
                    incident.message2 = "Produits vérifiés"
                    incident.message3 = "Vu"
                elif numero == 5:
                    incident.ack1 = True
                    incident.message1 = "Intervention prévue"
                incident.cloturer(m.date)
                incident = None
        self.stdout.write(f"{len(mesures)} mesures et {numero} incidents simulés ajoutés")
