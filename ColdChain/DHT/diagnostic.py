
"""Diagnostic de la cause par k plus proches voisins (entraîné sur des scénarios simulés)."""
import random
from collections import Counter
from datetime import timedelta
from .models import Dht11

CONSEILS = {
    "Fonctionnement normal": "Aucune action nécessaire.",
    "Porte ouverte": "Vérifiez que la porte est bien fermée.",
    "Panne du compresseur": "Contactez le technicien et préparez le transfert des produits.",
    "Thermostat trop froid": "Augmentez la consigne du thermostat.",
}


def exemples():
    """(température, variation sur 5 min, variation sur 10 min) -> cause"""
    r = random.Random(1)
    u = r.uniform
    data = []
    for _ in range(150):
        data.append(((u(3, 7), u(-0.4, 0.4), u(-0.7, 0.7)), "Fonctionnement normal"))
        saut = u(1.5, 5)
        data.append(((u(6, 13), saut, saut + u(-0.4, 0.6)), "Porte ouverte"))
        pente = u(0.1, 0.25)
        data.append(((u(7, 16), 5 * pente, 10 * pente), "Panne du compresseur"))
        data.append(((u(-2, 2), u(-1, 0.2), u(-2, 0.3)), "Thermostat trop froid"))
    return data


BASE = exemples()


def diagnostiquer():
    m = Dht11.objects.order_by("-date").first()
    if not m:
        return None
    x = [m.temperature]
    for k in [5, 10]:
        cible = m.date - timedelta(minutes=k)
        p = Dht11.objects.filter(date__lte=cible, date__gte=cible - timedelta(minutes=2)).order_by("-date").first()
        if not p:
            return None
        x.append(m.temperature - p.temperature)

    def distance(e):
        return sum(((a - b) / echelle) ** 2 for a, b, echelle in zip(x, e[0], [4, 1, 2]))

    voisins = Counter(cause for _, cause in sorted(BASE, key=distance)[:7])
    cause, votes = voisins.most_common(1)[0]
    return {"cause": cause, "confiance": round(100 * votes / 7), "conseil": CONSEILS[cause]}
