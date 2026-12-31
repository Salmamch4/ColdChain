import json
from datetime import timedelta
from pathlib import Path
from .models import Dht11

MODELE = json.loads((Path(__file__).parent / "modele_ia.json").read_text())


def predire():
    """Température prévue dans 15 min, ou None si l'historique est insuffisant."""
    m = Dht11.objects.order_by("-date").first()
    if not m:
        return None
    x = [m.temperature, m.humidity]
    for k in [5, 10, 15]:
        cible = m.date - timedelta(minutes=k)
        p = Dht11.objects.filter(date__lte=cible, date__gte=cible - timedelta(minutes=2)).order_by("-date").first()
        if not p:
            return None
        x.append(p.temperature)
    return round(MODELE["intercept"] + sum(c * v for c, v in zip(MODELE["coef"], x)), 1)
