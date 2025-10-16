from django.urls import path
from . import views

app_name = 'yape'

urlpatterns = [
    path("listar/", views.listar_yapeos, name="listar_yapeos"),
    path("api/listar-yapeos/", views.listar_yapeos_api, name="listar_yapeos_api"),
]