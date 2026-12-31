from django.conf import settings
from django.core.mail import send_mail
from .models import Incident


def notifier(message):
    try:
        send_mail("Alerte Temperature - Cold Chain", message,
                  settings.EMAIL_HOST_USER, ["salmamch06@gmail.com"])
    except Exception as e:
        print("Erreur mail :", e)
    try:
        import telebot
        telebot.TeleBot(settings.TELEGRAM_TOKEN).send_message(settings.TELEGRAM_CHAT_ID, message)
    except Exception as e:
        print("Erreur Telegram :", e)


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
    elif incident:
        incident.cloturer(mesure.date)
