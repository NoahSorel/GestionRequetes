# requetes/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.contrib.auth import authenticate, login, logout
from .decorators import etudiant_requis, chef_requis, delegue_requis
from django.contrib.auth.hashers import make_password
from .models import (Requete, Etudiant, ChefDepartement,
                     Enseignant, Directeur, Delegation, DemandeInscription)
from .forms import (RequeteForm, TraiterRequeteForm,
                    DeleguerForm, CommentaireForm, InscriptionForm)
from .models import RequeteENSPM, TypeRequete
from .forms  import RequeteENSPMForm


# ─────────────────────────────────────────────
# PAGES PUBLIQUES
# ─────────────────────────────────────────────

def accueil(request):
    """Page d'accueil publique."""
    return render(request, 'requetes/accueil.html')


def connexion(request):
    """Page de connexion unique pour les 3 acteurs."""
    if request.user.is_authenticated:
        return redirect('requetes:tableau_de_bord')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()

        user = authenticate(request, username=username, password=password)

        if user is not None:
            if user.is_active:
                login(request, user)
                messages.success(request,
                    f"Bienvenue, {user.get_full_name() or user.username} !")
                next_url = request.GET.get('next')
                if next_url:
                    return redirect(next_url)
                return redirect('requetes:tableau_de_bord')
            else:
                messages.error(request,
                    "Votre compte est désactivé. Contactez l'administrateur.")
        else:
            messages.error(request,
                "Identifiants incorrects. Vérifiez votre nom d'utilisateur "
                "et mot de passe.")

    return render(request, 'requetes/auth/connexion.html')


@login_required
def deconnexion(request):
    """Déconnecte l'utilisateur."""
    nom = request.user.get_full_name() or request.user.username
    logout(request)
    messages.info(request, f"Au revoir, {nom}. Vous avez été déconnecté.")
    return redirect('requetes:connexion')


# ─────────────────────────────────────────────
# ROUTEUR DE RÔLES
# ─────────────────────────────────────────────

@login_required
def tableau_de_bord(request):
    """Redirige vers le bon tableau de bord selon le rôle."""
    user = request.user

    if hasattr(user, 'profil_etudiant'):
        return redirect('requetes:mes_requetes')

    if hasattr(user, 'profil_chef'):
        return redirect('requetes:chef_liste_requetes')

    if hasattr(user, 'profil_enseignant') or hasattr(user, 'profil_directeur'):
        return redirect('requetes:mes_delegations')

    if user.is_staff:
        return redirect('/admin/')

    messages.warning(request,
        "Votre compte n'a pas de profil assigné. "
        "Contactez l'administrateur.")
    return redirect('requetes:connexion')


# ─────────────────────────────────────────────
# VUES ÉTUDIANT
# ─────────────────────────────────────────────

@etudiant_requis
def mes_requetes(request):
    """Liste des requêtes de l'étudiant connecté."""
    etudiant = get_object_or_404(Etudiant, user=request.user)

    requetes = Requete.objects.filter(
        etudiant=etudiant
    ).select_related('type_requete', 'chef').order_by('-date_creation')

    stats = {
        'total':      requetes.count(),
        'en_attente': requetes.filter(statut='en_attente').count(),
        'en_cours':   requetes.filter(statut='en_cours').count(),
        'approuvees': requetes.filter(statut='approuvee').count(),
        'rejetees':   requetes.filter(statut='rejetee').count(),
    }

    return render(request, 'requetes/etudiant/mes_requetes.html', {
        'requetes': requetes,
        'stats':    stats,
        'etudiant': etudiant,
    })


@etudiant_requis
def soumettre_requete(request):
    """Formulaire de soumission d'une requête."""
    etudiant = get_object_or_404(Etudiant, user=request.user)

    if request.method == 'POST':
        form = RequeteForm(request.POST, request.FILES)
        if form.is_valid():
            requete          = form.save(commit=False)
            requete.etudiant = etudiant
            try:
                requete.chef = ChefDepartement.objects.get(
                    departement=etudiant.departement
                )
            except ChefDepartement.DoesNotExist:
                messages.error(request,
                    "Aucun chef de département trouvé pour votre filière.")
                return render(request,
                    'requetes/etudiant/soumettre.html', {'form': form})
            requete.save()
            messages.success(request,
                f"Votre requête '{requete.titre}' a bien été soumise !")
            return redirect('requetes:mes_requetes')
    else:
        form = RequeteForm()

    return render(request, 'requetes/etudiant/soumettre.html', {
        'form': form
    })


@login_required
def detail_requete(request, pk):
    """Détail d'une requête — accessible par l'étudiant ET le chef."""
    requete = get_object_or_404(Requete, pk=pk)

    # Vérifier que l'utilisateur a le droit de voir cette requête
    user = request.user
    a_acces = (
        # L'étudiant propriétaire
        (hasattr(user, 'profil_etudiant') and
         requete.etudiant == user.profil_etudiant)
        or
        # Le chef du département
        (hasattr(user, 'profil_chef') and
         requete.chef == user.profil_chef)
        or
        # L'enseignant délégué
        (hasattr(user, 'profil_enseignant') and
         hasattr(requete, 'delegation') and
         requete.delegation.enseignant == user.profil_enseignant)
        or
        # Le directeur délégué
        (hasattr(user, 'profil_directeur') and
         hasattr(requete, 'delegation') and
         requete.delegation.directeur == user.profil_directeur)
        or
        # Superadmin
        user.is_staff
    )

    if not a_acces:
        messages.error(request, "Vous n'avez pas accès à cette requête.")
        return redirect('requetes:tableau_de_bord')

    form_commentaire = CommentaireForm()

    if request.method == 'POST':
        form_commentaire = CommentaireForm(request.POST)
        if form_commentaire.is_valid():
            commentaire         = form_commentaire.save(commit=False)
            commentaire.requete = requete
            commentaire.auteur  = request.user
            commentaire.save()
            messages.success(request, "Commentaire ajouté.")
            return redirect('requetes:detail_requete', pk=pk)

    commentaires = requete.commentaires.select_related('auteur').all()
    return render(request, 'requetes/detail_requete.html', {
        'requete':      requete,
        'commentaires': commentaires,
        'form':         form_commentaire,
    })


# ─────────────────────────────────────────────
# VUES CHEF DE DÉPARTEMENT
# ─────────────────────────────────────────────

@chef_requis
def chef_liste_requetes(request):
    """Tableau de bord du chef : toutes ses requêtes reçues."""
    chef     = get_object_or_404(ChefDepartement, user=request.user)
    requetes = Requete.objects.filter(
        chef=chef
    ).select_related('etudiant__user', 'type_requete').order_by('-date_creation')

    statut = request.GET.get('statut')
    if statut:
        requetes = requetes.filter(statut=statut)

    stats = {
        'en_attente': Requete.objects.filter(
            chef=chef, statut='en_attente').count(),
        'en_cours':   Requete.objects.filter(
            chef=chef, statut='en_cours').count(),
        'traitees':   Requete.objects.filter(
            chef=chef,
            statut__in=['approuvee', 'rejetee', 'cloturee']).count(),
    }

    return render(request, 'requetes/chef/liste.html', {
        'requetes':      requetes,
        'stats':         stats,
        'statut_filtre': statut,
        'chef':          chef,
    })


@chef_requis
def chef_traiter(request, pk):
    """Le chef traite directement une requête."""
    chef    = get_object_or_404(ChefDepartement, user=request.user)
    requete = get_object_or_404(Requete, pk=pk, chef=chef)

    if request.method == 'POST':
        form = TraiterRequeteForm(request.POST, instance=requete)
        if form.is_valid():
            req              = form.save(commit=False)
            req.date_reponse = timezone.now()
            req.save()
            messages.success(request,
                f"Requête '{requete.titre}' traitée avec succès.")
            return redirect('requetes:chef_liste_requetes')
    else:
        form = TraiterRequeteForm(instance=requete)

    return render(request, 'requetes/chef/traiter.html', {
        'form':    form,
        'requete': requete,
    })


@chef_requis
def chef_deleguer(request, pk):
    """Le chef délègue une requête à un enseignant ou directeur."""
    chef    = get_object_or_404(ChefDepartement, user=request.user)
    requete = get_object_or_404(Requete, pk=pk, chef=chef)

    if request.method == 'POST':
        form = DeleguerForm(request.POST)
        if form.is_valid():
            delegation         = form.save(commit=False)
            delegation.requete = requete
            delegation.chef    = chef
            delegation.save()
            requete.statut = 'en_cours'
            requete.save()
            messages.success(request,
                f"Requête déléguée à {delegation.get_destinataire()}.")
            return redirect('requetes:chef_liste_requetes')
    else:
        form = DeleguerForm()

    return render(request, 'requetes/chef/deleguer.html', {
        'form':    form,
        'requete': requete,
    })


# ─────────────────────────────────────────────
# VUES DÉLÉGUÉ (ENSEIGNANT / DIRECTEUR)
# ─────────────────────────────────────────────

@delegue_requis
def mes_delegations(request):
    """Liste des délégations reçues."""
    user = request.user

    if hasattr(user, 'profil_enseignant'):
        delegations = Delegation.objects.filter(
            enseignant=user.profil_enseignant
        )
    elif hasattr(user, 'profil_directeur'):
        delegations = Delegation.objects.filter(
            directeur=user.profil_directeur
        )
    else:
        delegations = Delegation.objects.none()

    return render(request, 'requetes/delegations/liste.html', {
        'delegations': delegations.select_related(
            'requete__etudiant__user', 'requete__type_requete'
        ).order_by('-date_delegation'),
    })


@delegue_requis
def traiter_delegation(request, pk):
    """Traitement d'une délégation reçue."""
    delegation = get_object_or_404(Delegation, pk=pk)

    if request.method == 'POST':
        reponse = request.POST.get('reponse', '').strip()
        if reponse:
            delegation.reponse_delegation   = reponse
            delegation.statut               = 'traitee'
            delegation.save()
            delegation.requete.statut       = 'approuvee'
            delegation.requete.reponse      = reponse
            delegation.requete.date_reponse = timezone.now()
            delegation.requete.save()
            messages.success(request, "Délégation traitée avec succès.")
            return redirect('requetes:mes_delegations')

    return render(request, 'requetes/delegations/traiter.html', {
        'delegation': delegation,
    })

def inscription(request):
    """Page d'inscription pour les nouveaux utilisateurs."""
    if request.user.is_authenticated:
        return redirect('requetes:tableau_de_bord')

    if request.method == 'POST':
        form = InscriptionForm(request.POST, request.FILES)
        if form.is_valid():
            demande          = form.save(commit=False)
            # Hasher le mot de passe avant de le stocker
            demande.password = make_password(form.cleaned_data['password'])
            demande.statut   = 'en_attente'
            demande.save()
            messages.success(request,
                "Votre demande d'inscription a été soumise avec succès ! "
                "Vous recevrez une confirmation après validation "
                "par l'administrateur."
            )
            return redirect('requetes:connexion')
    else:
        form = InscriptionForm()

    return render(request, 'requetes/auth/inscription.html', {
        'form': form
    })

@etudiant_requis
def soumettre_fiche_enspm(request):
    """Formulaire fiche officielle ENSPM Maroua."""
    etudiant = get_object_or_404(Etudiant, user=request.user)

    if request.method == 'POST':
        form = RequeteENSPMForm(request.POST, request.FILES)
        if form.is_valid():

            # Trouver le chef du département
            chefs = ChefDepartement.objects.filter(
                departement=etudiant.departement
            )
            if not chefs.exists():
                messages.error(request,
                    "Aucun chef de département trouvé. "
                    "Contactez l'administrateur.")
                return render(request,
                    'requetes/etudiant/fiche_enspm.html', {'form': form})

            # Créer la requête principale
            objet_display = dict(RequeteENSPM.OBJETS).get(
                form.cleaned_data['objet'], ''
            )
            requete = Requete.objects.create(
                etudiant     = etudiant,
                chef         = chefs.first(),
                type_requete = TypeRequete.objects.get_or_create(
                    libelle='Fiche ENSPM'
                )[0],
                titre       = f"Fiche ENSPM — {objet_display}",
                description = form.cleaned_data['commentaires'],
                statut      = 'en_attente',
            )

            # Créer la fiche ENSPM liée
            fiche             = form.save(commit=False)
            fiche.requete     = requete
            fiche.save()

            messages.success(request,
                "Votre fiche de requête a bien été soumise !")
            return redirect('requetes:mes_requetes')
    else:
        form = RequeteENSPMForm()

    return render(request, 'requetes/etudiant/fiche_enspm.html', {
        'form':    form,
        'etudiant': etudiant,
    })