from django.db import models
from django.contrib.auth.models import User
# User est le modèle d'utilisateur intégré à Django
# il gère déjà : nom, email, mot de passe, connexion

# ─────────────────────────────────────────────
# TYPE DE REQUÊTE
# ─────────────────────────────────────────────
class TypeRequete(models.Model):
    """Les catégories de requêtes possibles."""

    libelle = models.CharField(
        max_length=100,
        verbose_name="Libellé"
    )
    description = models.TextField(
        blank=True,
        verbose_name="Description"
    )

    class Meta:
        verbose_name        = "Type de requête"
        verbose_name_plural = "Types de requêtes"
        ordering            = ['libelle']

    def __str__(self):
        return self.libelle


# ─────────────────────────────────────────────
# PROFIL ÉTUDIANT
# ─────────────────────────────────────────────
class Etudiant(models.Model):
    """Profil étendu d'un étudiant, lié au User Django."""

    # OneToOneField = chaque User a UN SEUL profil étudiant
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,   # si User supprimé → profil supprimé
        related_name='profil_etudiant'
    )
    matricule  = models.CharField(max_length=20, unique=True)
    filiere    = models.CharField(max_length=100)
    niveau     = models.CharField(
        max_length=20,
        choices=[                   # liste déroulante dans les formulaires
            ('ESB1', 'Niveau 1'),
            ('ESB2', 'Niveau 2'),
            ('IT3', 'Niveau 3'),
            ('IC1', 'Niveau 4'),
            ('IC2', 'Niveau 5'),
        ]
    )
    departement = models.CharField(max_length=100)
    photo       = models.ImageField(
        upload_to='photos_etudiants/',
        blank=True,
        null=True
    )

    class Meta:
        verbose_name        = "Étudiant"
        verbose_name_plural = "Étudiants"

    def __str__(self):
        return f"{self.user.get_full_name()} — {self.matricule}"

    def get_nom_complet(self):
        return self.user.get_full_name()


# ─────────────────────────────────────────────
# PROFIL CHEF DE DÉPARTEMENT
# ─────────────────────────────────────────────
class ChefDepartement(models.Model):
    """Chef de département qui reçoit et traite les requêtes."""

    user        = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profil_chef'
    )
    departement = models.CharField(max_length=100)
    bureau      = models.CharField(max_length=100)

    class Meta:
        verbose_name        = "Chef de département"
        verbose_name_plural = "Chefs de département"

    def __str__(self):
        return f"Chef dept. {self.departement} — {self.user.get_full_name()}"


# ─────────────────────────────────────────────
# PROFIL ENSEIGNANT
# ─────────────────────────────────────────────
class Enseignant(models.Model):
    """Enseignant pouvant recevoir des délégations."""

    user        = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profil_enseignant'
    )
    grade       = models.CharField(max_length=100)
    specialite  = models.CharField(max_length=100)
    departement = models.CharField(max_length=100)

    class Meta:
        verbose_name        = "Enseignant"
        verbose_name_plural = "Enseignants"

    def __str__(self):
        return f"{self.grade} {self.user.get_full_name()}"


# ─────────────────────────────────────────────
# PROFIL DIRECTEUR
# ─────────────────────────────────────────────
class Directeur(models.Model):
    """Directeur pouvant recevoir des délégations de haut niveau."""

    user   = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profil_directeur'
    )
    mandat = models.CharField(max_length=20)  # ex: "2022-2026"

    class Meta:
        verbose_name = "Directeur"

    def __str__(self):
        return f"Directeur {self.user.get_full_name()}"


# ─────────────────────────────────────────────
# REQUÊTE (table centrale)
# ─────────────────────────────────────────────
class Requete(models.Model):
    """Requête soumise par un étudiant à son chef de département."""

    STATUTS = [
        ('en_attente', 'En attente'),
        ('en_cours',   'En cours de traitement'),
        ('approuvee',  'Approuvée'),
        ('rejetee',    'Rejetée'),
        ('cloturee',   'Clôturée'),
    ]

    # Relations
    etudiant      = models.ForeignKey(
        Etudiant,
        on_delete=models.CASCADE,
        related_name='requetes'
    )
    chef          = models.ForeignKey(
        ChefDepartement,
        on_delete=models.SET_NULL,
        null=True,
        related_name='requetes_recues'
    )
    type_requete  = models.ForeignKey(
        TypeRequete,
        on_delete=models.PROTECT,   # interdit la suppression si des requêtes existent
        related_name='requetes'
    )

    # Contenu
    titre         = models.CharField(max_length=200)
    description   = models.TextField()
    piece_jointe  = models.FileField(
        upload_to='pieces_jointes/',
        blank=True,
        null=True
    )

    # Statut & dates
    statut        = models.CharField(
        max_length=20,
        choices=STATUTS,
        default='en_attente'
    )
    date_creation    = models.DateTimeField(auto_now_add=True)  # rempli automatiquement
    date_modification = models.DateTimeField(auto_now=True)      # mis à jour automatiquement

    # Réponse finale
    reponse       = models.TextField(blank=True, null=True)
    date_reponse  = models.DateTimeField(blank=True, null=True)

    class Meta:
        verbose_name        = "Requête"
        verbose_name_plural = "Requêtes"
        ordering            = ['-date_creation']  # les plus récentes en premier

    def __str__(self):
        return f"[{self.get_statut_display()}] {self.titre} — {self.etudiant}"

    def est_deleguee(self):
        """Retourne True si la requête a été déléguée."""
        return hasattr(self, 'delegation')


# ─────────────────────────────────────────────
# DÉLÉGATION
# ─────────────────────────────────────────────
class Delegation(models.Model):
    """Délégation d'une requête par le chef vers un enseignant ou directeur."""

    DESTINATAIRES = [
        ('enseignant', 'Enseignant'),
        ('directeur',  'Directeur'),
    ]

    STATUTS = [
        ('en_attente', 'En attente'),
        ('traitee',    'Traitée'),
    ]

    # La requête concernée (une requête → une délégation max)
    requete       = models.OneToOneField(
        Requete,
        on_delete=models.CASCADE,
        related_name='delegation'
    )
    chef          = models.ForeignKey(
        ChefDepartement,
        on_delete=models.CASCADE,
        related_name='delegations_envoyees'
    )

    # Destinataire : soit enseignant, soit directeur (un seul à la fois)
    type_destinataire = models.CharField(max_length=20, choices=DESTINATAIRES)
    enseignant    = models.ForeignKey(
        Enseignant,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='delegations_recues'
    )
    directeur     = models.ForeignKey(
        Directeur,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='delegations_recues'
    )

    motif         = models.TextField()
    date_delegation = models.DateTimeField(auto_now_add=True)
    statut        = models.CharField(
        max_length=20,
        choices=STATUTS,
        default='en_attente'
    )
    reponse_delegation = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name = "Délégation"

    def __str__(self):
        dest = self.enseignant or self.directeur
        return f"Délégation de '{self.requete.titre}' → {dest}"

    def get_destinataire(self):
        """Retourne l'objet destinataire (enseignant ou directeur)."""
        if self.type_destinataire == 'enseignant':
            return self.enseignant
        return self.directeur


# ─────────────────────────────────────────────
# COMMENTAIRE
# ─────────────────────────────────────────────
class Commentaire(models.Model):
    """Commentaire ou échange sur une requête."""

    requete   = models.ForeignKey(
        Requete,
        on_delete=models.CASCADE,
        related_name='commentaires'
    )
    auteur    = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='commentaires'
    )
    contenu   = models.TextField()
    date      = models.DateTimeField(auto_now_add=True)
    est_interne = models.BooleanField(
        default=False,
        help_text="Visible uniquement par le personnel (pas l'étudiant)"
    )

    class Meta:
        verbose_name = "Commentaire"
        ordering     = ['date']

    def __str__(self):
        return f"Commentaire de {self.auteur} sur '{self.requete.titre}'"

# requetes/models.py  — ajouter à la fin

class DemandeInscription(models.Model):
    """Demande d'inscription en attente de validation par l'admin."""

    ROLES = [
        ('etudiant',   'Étudiant'),
        ('enseignant', 'Enseignant'),
        ('chef',       'Chef de département'),
    ]

    STATUTS = [
        ('en_attente', 'En attente'),
        ('approuvee',  'Approuvée'),
        ('rejetee',    'Rejetée'),
    ]

    # Informations personnelles
    nom        = models.CharField(max_length=100)
    prenom     = models.CharField(max_length=100)
    email      = models.EmailField(unique=True)
    username   = models.CharField(max_length=50, unique=True)
    password   = models.CharField(max_length=128)  # stocké hashé

    # Rôle demandé
    role = models.CharField(max_length=20, choices=ROLES)

    # Informations selon le rôle
    departement = models.CharField(max_length=100, blank=True)
    matricule   = models.CharField(max_length=20,  blank=True)
    filiere     = models.CharField(max_length=100, blank=True)
    niveau      = models.CharField(
        max_length=20, blank=True,
        choices=[
            ('ESB1','Niveau 1'), ('ESB2','Niveau 2'), ('IT3','Niveau 3'),
            ('IC1','Niveau 4'),  ('IC2','Niveau 5'),
        ]
    )
    grade      = models.CharField(max_length=100, blank=True)
    specialite = models.CharField(max_length=100, blank=True)
    bureau     = models.CharField(max_length=100, blank=True)

    # Document justificatif
    document_justificatif = models.FileField(
        upload_to='justificatifs/',
        help_text="Carte étudiante, attestation, arrêté de nomination..."
    )

    # Suivi
    statut         = models.CharField(
        max_length=20, choices=STATUTS, default='en_attente'
    )
    date_demande   = models.DateTimeField(auto_now_add=True)
    date_traitement = models.DateTimeField(null=True, blank=True)
    motif_rejet    = models.TextField(blank=True)

    class Meta:
        verbose_name        = "Demande d'inscription"
        verbose_name_plural = "Demandes d'inscription"
        ordering            = ['-date_demande']

    def __str__(self):
        return f"{self.prenom} {self.nom} ({self.get_role_display()}) — {self.get_statut_display()}"

    # requetes/models.py — ajouter à la fin

class RequeteENSPM(models.Model):
        """Fiche de synthèse pour requête — format officiel ENSPM Maroua."""

        OBJETS = [
            ('note_examen', 'Note Examen'),
            ('note_ds_cc',  'Note DS (CC)'),
            ('note_tp',     'Note TP'),
            ('note_tpe',    'Note TPE'),
            ('autre',       'Autre'),
        ]

        # Relation avec la requête principale
        requete = models.OneToOneField(
            Requete,
            on_delete=models.CASCADE,
            related_name='fiche_enspm'
        )

        # Champs de la fiche
        nom_ue          = models.CharField(
            max_length=200,
            verbose_name="Nom et code de l'UE"
        )
        objet           = models.CharField(
            max_length=20,
            choices=OBJETS,
            verbose_name="Objet de la requête"
        )
        commentaires    = models.TextField(
            verbose_name="Commentaires"
        )
        piece_jointe    = models.FileField(
            upload_to='fiches_enspm/',
            blank=True, null=True,
            verbose_name="Pièces justificatives"
        )
        date_depot      = models.DateField(auto_now_add=True)

        class Meta:
            verbose_name        = "Fiche ENSPM"
            verbose_name_plural = "Fiches ENSPM"

        def __str__(self):
            return f"Fiche ENSPM — {self.requete.titre}"