from django.urls import path

from . import views

urlpatterns = [
    path("", views.basvuru_formu, name="basvuru_formu"),
]