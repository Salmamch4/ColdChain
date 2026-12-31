from django.contrib.auth import views as auth_views
from django.urls import path
from . import views, views_users
from .api import Dlist, Dhtviews

urlpatterns = [
    path("", views.dashboard, name="home"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("data/", views.data, name="data"),
    path("export/", views.export_csv, name="export"),
    path("utilisateurs/", views_users.utilisateurs, name="utilisateurs"),
    path("utilisateurs/<int:pk>/", views_users.modifier, name="modifier_user"),
    path("utilisateurs/<int:pk>/supprimer/", views_users.supprimer, name="supprimer_user"),
    path("incidents/", views.incidents, name="incidents"),
    path("incidents/<int:pk>/ack/", views.acquitter, name="ack"),
    path("login/", auth_views.LoginView.as_view(template_name="DHT/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("list/", Dlist, name="dht-list"),
    path("post/", Dhtviews.as_view(), name="dht-create"),
]
