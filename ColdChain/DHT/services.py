from django.conf import settings
from django.core.mail import send_mail
from django.core.cache import cache
from .ia import predire
from .models import Dht11, Incident, Operateur


def notifier(message, role="TECH"):
    profil = Operateur.objects.filter(role=role).first()
    email = (profil and profil.user.email) or "salmamch06@gmail.com"
    try:
        send_mail("Alerte Temperature - Cold Chain", message,
                  settings.EMAIL_HOST_USER, [email])
    except Exception as e:
        print("Erreur mail :", e)
    try:
        import telebot
        telebot.TeleBot(settings.TELEGRAM_TOKEN).send_message(settings.TELEGRAM_CHAT_ID, message)
    except Exception as e:
        print("Erreur Telegram :", e)


def escalader(incident):
    # 4e mesure hors plage -> Manager, 7e -> CEO (si pas encore acquitté)
    n = Dht11.objects.filter(date__gte=incident.debut).count()
    for seuil, role, ack in [(4, "MANAGER", incident.ack2), (7, "CEO", incident.ack3)]:
        if n == seuil and not ack:
            notifier(f"ESCALADE {role} : incident toujours en cours ({n} mesures hors plage)", role)


def prevenir(t):
    p = predire()
    # au maximum une alerte préventive toutes les 15 minutes
    if p is not None and not 2 <= p <= 8 and cache.add("alerte_preventive", True, 900):
        notifier(f"Alerte préventive IA : {t} °C maintenant, {p} °C prévu dans 15 min")


def traiter_mesure(mesure):
    t = mesure.temperature
    incident = Incident.objects.filter(en_cours=True).first()
    if t < 2 or t > 8:
        if incident is None:
            Incident.objects.create(debut=mesure.date, temperature_min=t, temperature_max=t)
            notifier(f"Alerte ! Temperature = {t} °C")
        else:
            incident.temperature_min = min(incident.temperature_min, t)
            incident.temperature_max = max(incident.temperature_max, t)
            incident.save()
            escalader(incident)
    else:
        if incident:
            incident.cloturer(mesure.date)
            notifier(f"Retour à la normale : {t} °C (durée {str(incident.duree).split('.')[0]})")
        prevenir(t)
