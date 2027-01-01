import csv
from datetime import timedelta
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from .diagnostic import diagnostiquer
from .ia import predire
from .models import Dht11, Incident, Operateur

NIVEAUX = {"TECH": 1, "MANAGER": 2, "CEO": 3}


def get_profil(user):
    return Operateur.objects.filter(user=user).first()


def mesures_filtrees(f):
    if f == "100":
        return list(Dht11.objects.order_by("-date")[:100])[::-1]
    heures = 192 if f == "8j" else 24
    return Dht11.objects.filter(date__gte=timezone.now() - timedelta(hours=heures)).order_by("date")


@login_required
def dashboard(request):
    return render(request, "DHT/dashboard.html", {"profil": get_profil(request.user)})


@login_required
def data(request):
    points = [[int(m.date.timestamp() * 1000), m.temperature, m.humidity]
              for m in mesures_filtrees(request.GET.get("f"))]
    m = Dht11.objects.order_by("-date").first()
    i = Incident.objects.order_by("-debut").first()

    def fmt(d):
        return timezone.localtime(d).strftime("%d/%m %H:%M:%S") if d else None

    return JsonResponse({
        "points": points,
        "journal": [{"id": x.id, "debut": fmt(x.debut), "fin": fmt(x.fin), "en_cours": x.en_cours,
                     "max": x.temperature_max, "min": x.temperature_min, "ack": x.ack1 + x.ack2 + x.ack3}
                    for x in Incident.objects.order_by("-debut")[:6]],
        "prediction": predire(),
        "diagnostic": diagnostiquer(),
        "last": m and {"t": m.temperature, "h": m.humidity, "date": fmt(m.date)},
        "incident": i and {"debut": fmt(i.debut), "fin": fmt(i.fin), "en_cours": i.en_cours},
    })


@login_required
def export_csv(request):
    reponse = HttpResponse(content_type="text/csv; charset=utf-8")
    reponse["Content-Disposition"] = 'attachment; filename="mesures.csv"'
    reponse.write("\ufeff")
    writer = csv.writer(reponse, delimiter=";")
    writer.writerow(["id", "date", "temperature", "humidite"])
    for m in mesures_filtrees(request.GET.get("f")):
        writer.writerow([m.id, timezone.localtime(m.date).strftime("%d/%m/%Y %H:%M:%S"),
                         m.temperature, m.humidity])
    return reponse


@login_required
def incidents(request):
    profil = get_profil(request.user)
    if not profil and not request.user.is_superuser:
        return HttpResponseForbidden("Profil requis")
    liste = Incident.objects.order_by("-debut")
    for i in liste:
        i.deja_ack = profil and getattr(i, f"ack{NIVEAUX[profil.role]}")
    return render(request, "DHT/incidents.html", {"incidents": liste, "profil": profil})


@login_required
@require_POST
def acquitter(request, pk):
    profil = get_profil(request.user)
    if not profil:
        return HttpResponseForbidden("Profil requis")
    incident = get_object_or_404(Incident, pk=pk)
    n = NIVEAUX[profil.role]
    if getattr(incident, f"ack{n}"):
        return HttpResponseForbidden("Deja acquitte")
    setattr(incident, f"ack{n}", True)
    setattr(incident, f"message{n}", request.POST.get("message", ""))
    incident.save(update_fields=[f"ack{n}", f"message{n}"])
    return redirect("incidents")
