from django.urls import path
from . import views


urlpatterns = [
    path('', views.home, name='home'),
    path('stream/', views.video_stream, name='video_stream'),
    path('etudiants/', views.etudiants, name='etudiants'),
    path('etudiants/<str:mat>/', views.fiche_etudiant, name='fiche_etudiant'),

    path('infractions/', views.infractions, name='infractions'),
    path('recidivistes/', views.recidivistes, name='recidivistes'),
    path('statistiques/', views.statistiques, name='statistiques'),
]