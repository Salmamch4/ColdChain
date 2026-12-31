from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.validators import validate_email
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .models import Operateur


def admin_seulement(vue):
    @login_required
    def controle(request, *args, **kwargs):
        if not request.user.is_superuser:
            raise PermissionDenied
        return vue(request, *args, **kwargs)
    return controle


def enregistrer(request, user):
    """Vérifie le formulaire puis enregistre le compte et son rôle."""
    email = request.POST.get("email", "").strip()
    role = request.POST.get("role", "")
    mdp = request.POST.get("password", "")
    try:
        if email:
            validate_email(email)
        if role and role not in Operateur.Role.values:
            raise ValidationError("Rôle inconnu.")
        if role and Operateur.objects.filter(role=role).exclude(user__username=user.username).exists():
            raise ValidationError(f"Le rôle {role} est déjà attribué.")
        if not user.pk:
            if not user.username:
                raise ValidationError("Nom d'utilisateur obligatoire.")
            if User.objects.filter(username=user.username).exists():
                raise ValidationError("Ce nom d'utilisateur existe déjà.")
            if not mdp:
                raise ValidationError("Mot de passe obligatoire.")
        if mdp:
            validate_password(mdp, user)
    except ValidationError as e:
        messages.error(request, " ".join(e.messages))
        return
    user.email = email
    if mdp:
        user.set_password(mdp)
    user.save()
    if role:
        Operateur.objects.update_or_create(
            user=user, defaults={"role": role, "telephone": request.POST.get("telephone", "").strip()[:25]})
    else:
        Operateur.objects.filter(user=user).delete()
    messages.success(request, f"Compte {user.username} enregistré.")


@admin_seulement
def utilisateurs(request):
    if request.method == "POST":
        enregistrer(request, User(username=request.POST.get("username", "").strip()[:150]))
        return redirect("utilisateurs")
    comptes = [(u, Operateur.objects.filter(user=u).first()) for u in User.objects.order_by("username")]
    return render(request, "DHT/utilisateurs.html", {"comptes": comptes, "roles": Operateur.Role.choices})


@admin_seulement
@require_POST
def modifier(request, pk):
    enregistrer(request, get_object_or_404(User, pk=pk))
    return redirect("utilisateurs")


@admin_seulement
@require_POST
def supprimer(request, pk):
    user = get_object_or_404(User, pk=pk)
    if user.is_superuser:
        messages.error(request, "Impossible de supprimer un administrateur.")
    else:
        user.delete()
        messages.success(request, "Compte supprimé.")
    return redirect("utilisateurs")
