from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import Dht11, Incident, Operateur

admin.site.site_header = "Cold Chain - Administration"


class OperateurInline(admin.StackedInline):
    model = Operateur
    can_delete = False


class CompteAdmin(UserAdmin):
    inlines = [OperateurInline]
    list_display = ["username", "email", "role", "is_staff", "is_active"]

    @admin.display(description="Rôle")
    def role(self, user):
        profil = Operateur.objects.filter(user=user).first()
        return profil.get_role_display() if profil else "-"


admin.site.unregister(User)
admin.site.register(User, CompteAdmin)


@admin.register(Operateur)
class OperateurAdmin(admin.ModelAdmin):
    list_display = ["user", "role", "telephone"]


@admin.register(Dht11)
class Dht11Admin(admin.ModelAdmin):
    list_display = ["id", "date", "temperature", "humidity"]
    list_filter = ["date"]


@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = ["id", "debut", "fin", "en_cours", "temperature_min", "temperature_max", "ack1", "ack2", "ack3"]
    list_filter = ["en_cours", "debut"]
