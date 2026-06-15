# requetes/decorators.py

from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def etudiant_requis(vue):
    @wraps(vue)
    def wrapper(request, *args, **kwargs):
        # Pas connecté → page de connexion
        if not request.user.is_authenticated:
            return redirect('requetes:connexion')
        # Connecté mais pas étudiant → tableau de bord
        if not hasattr(request.user, 'profil_etudiant'):
            messages.error(request, "Accès réservé aux étudiants.")
            return redirect('requetes:connexion')
        # OK → exécuter la vue
        return vue(request, *args, **kwargs)  # ← le return est crucial
    return wrapper


def chef_requis(vue):
    @wraps(vue)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('requetes:connexion')
        if not hasattr(request.user, 'profil_chef'):
            messages.error(request, "Accès réservé aux chefs de département.")
            return redirect('requetes:connexion')
        return vue(request, *args, **kwargs)
    return wrapper


def delegue_requis(vue):
    @wraps(vue)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('requetes:connexion')
        user = request.user
        if not (hasattr(user, 'profil_enseignant') or
                hasattr(user, 'profil_directeur')):
            messages.error(request, "Accès réservé aux délégués.")
            return redirect('requetes:connexion')
        return vue(request, *args, **kwargs)
    return wrapper