from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password
from django.utils import timezone
from .models import (
    DemandeInscription, TypeRequete, Etudiant, ChefDepartement,
    Enseignant, Directeur, Requete, Delegation, Commentaire
)

# ── Admin Requête (le plus important) ────────────────────────
class CommentaireInline(admin.TabularInline):
    """Affiche les commentaires directement dans la page requête."""
    model  = Commentaire
    extra  = 1   # nombre de lignes vides par défaut

class DelegationInline(admin.StackedInline):
    """Affiche la délégation directement dans la page requête."""
    model = Delegation
    extra = 0

@admin.register(Requete)
class RequeteAdmin(admin.ModelAdmin):
    list_display  = ['titre', 'etudiant', 'type_requete',
                     'statut', 'date_creation']
    list_filter   = ['statut', 'type_requete', 'date_creation']
    search_fields = ['titre', 'etudiant__user__last_name',
                     'etudiant__matricule']
    inlines       = [DelegationInline, CommentaireInline]
    readonly_fields = ['date_creation', 'date_modification']

# ── Autres modèles ────────────────────────────────────────────
@admin.register(TypeRequete)
class TypeRequeteAdmin(admin.ModelAdmin):
    list_display = ['libelle', 'description']

@admin.register(Etudiant)
class EtudiantAdmin(admin.ModelAdmin):
    list_display  = ['matricule', 'get_nom', 'filiere',
                     'niveau', 'departement']
    search_fields = ['matricule', 'user__last_name']

    def get_nom(self, obj):
        return obj.user.get_full_name()
    get_nom.short_description = "Nom complet"

@admin.register(ChefDepartement)
class ChefAdmin(admin.ModelAdmin):
    list_display = ['get_nom', 'departement', 'bureau']

    def get_nom(self, obj):
        return obj.user.get_full_name()
    get_nom.short_description = "Nom"

@admin.register(Enseignant)
class EnseignantAdmin(admin.ModelAdmin):
    list_display = ['get_nom', 'grade', 'specialite', 'departement']

    def get_nom(self, obj):
        return obj.user.get_full_name()
    get_nom.short_description = "Nom"

@admin.register(DemandeInscription)
class DemandeInscriptionAdmin(admin.ModelAdmin):
    list_display  = ['prenom', 'nom', 'role', 'email',
                     'statut', 'date_demande']
    list_filter   = ['statut', 'role']
    search_fields = ['nom', 'prenom', 'email', 'username']
    readonly_fields = ['date_demande', 'date_traitement',
                       'document_justificatif']
    actions = ['approuver_demandes', 'rejeter_demandes']

    def approuver_demandes(self, request, queryset):
        """Action admin : approuver les demandes sélectionnées."""
        approuvees = 0
        for demande in queryset.filter(statut='en_attente'):
            try:
                # 1. Créer le User Django
                user = User.objects.create(
                    username   = demande.username,
                    email      = demande.email,
                    first_name = demande.prenom,
                    last_name  = demande.nom,
                    password   = demande.password,  # déjà hashé
                    is_active  = True,
                )

                # 2. Créer le profil selon le rôle
                if demande.role == 'etudiant':
                    Etudiant.objects.create(
                        user        = user,
                        matricule   = demande.matricule,
                        filiere     = demande.filiere,
                        niveau      = demande.niveau,
                        departement = demande.departement,
                    )
                elif demande.role == 'enseignant':
                    Enseignant.objects.create(
                        user        = user,
                        grade       = demande.grade,
                        specialite  = demande.specialite,
                        departement = demande.departement,
                    )
                elif demande.role == 'chef':
                    ChefDepartement.objects.create(
                        user        = user,
                        departement = demande.departement,
                        bureau      = demande.bureau,
                    )

                # 3. Mettre à jour la demande
                demande.statut          = 'approuvee'
                demande.date_traitement = timezone.now()
                demande.save()
                approuvees += 1

            except Exception as e:
                self.message_user(
                    request,
                    f"Erreur pour {demande.username} : {e}",
                    level='error'
                )

        self.message_user(
            request,
            f"{approuvees} demande(s) approuvée(s) avec succès."
        )
    approuver_demandes.short_description = "✅ Approuver les demandes sélectionnées"

    def rejeter_demandes(self, request, queryset):
        """Action admin : rejeter les demandes sélectionnées."""
        queryset.filter(statut='en_attente').update(
            statut          = 'rejetee',
            date_traitement = timezone.now()
        )
        self.message_user(request, "Demandes rejetées.")
    rejeter_demandes.short_description = "❌ Rejeter les demandes sélectionnées"

admin.site.register(Directeur)
admin.site.register(Delegation)
admin.site.register(Commentaire)