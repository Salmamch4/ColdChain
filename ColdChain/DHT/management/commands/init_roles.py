from getpass import getpass
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from DHT.models import Operateur


class Command(BaseCommand):
    help = "Créer les comptes tech, manager et ceo"

    def handle(self, *args, **options):
        for nom, role in [("tech", "TECH"), ("manager", "MANAGER"), ("ceo", "CEO")]:
            if Operateur.objects.filter(role=role).exists():
                self.stdout.write(f"{role} existe déjà")
                continue
            user, nouveau = User.objects.get_or_create(username=nom, defaults={"first_name": nom.capitalize()})
            if nouveau:
                mdp = ""
                while not mdp:
                    mdp = getpass(f"Mot de passe pour {nom} : ")
                user.set_password(mdp)
                user.save()
            Operateur.objects.get_or_create(user=user, defaults={"role": role})
            self.stdout.write(f"{nom} -> {role}")
