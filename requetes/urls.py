from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'requetes'

urlpatterns = [

    # ── Pages communes ────────────────────────────────────────
    path('', views.accueil, name='accueil'),
    path('tableau-de-bord/', views.tableau_de_bord, name='tableau_de_bord'),

    # ── Authentification ──────────────────────────────────────
    path('connexion/',
         views.connexion, name='connexion'),

    path('deconnexion/',
         views.deconnexion, name='deconnexion'),

    # ── Tableaux de bord par rôle ─────────────────────────────
    path('tableau-de-bord/',
         views.tableau_de_bord, name='tableau_de_bord'),

    # ── Étudiant ──────────────────────────────────────────────
    path('mes-requetes/',
         views.mes_requetes, name='mes_requetes'),
    path('soumettre/',
         views.soumettre_requete, name='soumettre_requete'),
    path('requete/<int:pk>/',
         views.detail_requete, name='detail_requete'),

    # ── Chef de département ───────────────────────────────────
    path('chef/requetes/',
         views.chef_liste_requetes, name='chef_liste_requetes'),
    path('chef/requete/<int:pk>/traiter/',
         views.chef_traiter, name='chef_traiter'),
    path('chef/requete/<int:pk>/deleguer/',
         views.chef_deleguer, name='chef_deleguer'),

    # ── Enseignant / Directeur ────────────────────────────────
    path('delegations/',
         views.mes_delegations, name='mes_delegations'),
    path('delegation/<int:pk>/traiter/',
         views.traiter_delegation, name='traiter_delegation'),

      # Délégué
    path('delegations/',                  views.mes_delegations,    name='mes_delegations'),
    path('delegation/<int:pk>/traiter/',  views.traiter_delegation, name='traiter_delegation'),
    
    # requetes/urls.py — ajouter cette ligne
     path('inscription/', views.inscription, name='inscription'),

     # requetes/urls.py — ajouter
     path('soumettre/fiche-enspm/',
     views.soumettre_fiche_enspm, name='soumettre_fiche_enspm'),
]