from django import forms
from .models import Requete, Delegation, Commentaire, DemandeInscription
from django.contrib.auth.models import User
from .models import RequeteENSPM

class RequeteENSPMForm(forms.ModelForm):
    """Formulaire fiche officielle ENSPM."""

    class Meta:
        model  = RequeteENSPM
        fields = ['nom_ue', 'objet', 'commentaires', 'piece_jointe']
        widgets = {
            'nom_ue': forms.TextInput(attrs={
                'class':       'form-control',
                'placeholder': 'Ex: Mathématiques — MAT101'
            }),
            'objet': forms.RadioSelect(),   # cases à cocher comme le PDF
            'commentaires': forms.Textarea(attrs={
                'class': 'form-control',
                'rows':  8,
                'placeholder': 'Décrivez votre requête en détail...'
            }),
            'piece_jointe': forms.FileInput(attrs={
                'class':  'form-control',
                'accept': '.pdf,.jpg,.jpeg,.png'
            }),
        }
        labels = {
            'nom_ue':       "Nom et code de l'UE",
            'objet':        "Objet de la requête",
            'commentaires': "Commentaires",
            'piece_jointe': "Pièces justificatives (éventuellement)",
        }

class RequeteForm(forms.ModelForm):
    """Formulaire de soumission d'une requête par l'étudiant."""

    class Meta:
        model  = Requete
        fields = ['type_requete', 'titre', 'description', 'piece_jointe']
        widgets = {
            'titre': forms.TextInput(attrs={
                'class':       'form-control',
                'placeholder': 'Ex: Demande d\'attestation de scolarité'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows':  4,
                'placeholder': 'Décrivez votre demande en détail...'
            }),
            'type_requete': forms.Select(attrs={
                'class': 'form-select'
            }),
            'piece_jointe': forms.FileInput(attrs={
                'class': 'form-control'
            }),
        }
        labels = {
            'type_requete': 'Type de requête',
            'titre':        'Titre de la requête',
            'description':  'Description détaillée',
            'piece_jointe': 'Pièce jointe (optionnel)',
        }


class TraiterRequeteForm(forms.ModelForm):
    """Formulaire pour le chef qui traite directement."""

    class Meta:
        model  = Requete
        fields = ['statut', 'reponse']
        widgets = {
            'statut': forms.Select(attrs={'class': 'form-select'}),
            'reponse': forms.Textarea(attrs={
                'class': 'form-control',
                'rows':  4,
                'placeholder': 'Votre réponse à l\'étudiant...'
            }),
        }
        labels = {
            'statut':  'Nouveau statut',
            'reponse': 'Réponse officielle',
        }


class DeleguerForm(forms.ModelForm):
    """Formulaire pour déléguer une requête."""

    class Meta:
        model  = Delegation
        fields = ['type_destinataire', 'enseignant',
                  'directeur', 'motif']
        widgets = {
            'type_destinataire': forms.Select(attrs={
                'class': 'form-select',
                'onchange': 'toggleDestinataire(this.value)'
            }),
            'enseignant': forms.Select(attrs={'class': 'form-select'}),
            'directeur':  forms.Select(attrs={'class': 'form-select'}),
            'motif': forms.Textarea(attrs={
                'class': 'form-control',
                'rows':  3,
                'placeholder': 'Pourquoi déléguez-vous cette requête ?'
            }),
        }


class CommentaireForm(forms.ModelForm):
    """Formulaire pour ajouter un commentaire."""

    class Meta:
        model  = Commentaire
        fields = ['contenu', 'est_interne']
        widgets = {
            'contenu': forms.Textarea(attrs={
                'class':       'form-control',
                'rows':        3,
                'placeholder': 'Votre commentaire...'
            }),
        }

class InscriptionForm(forms.ModelForm):
    """Formulaire d'inscription avec upload de justificatif."""

    password  = forms.CharField(
        label="Mot de passe",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': '••••••••'
        })
    )
    password2 = forms.CharField(
        label="Confirmer le mot de passe",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': '••••••••'
        })
    )

    class Meta:
        model  = DemandeInscription
        fields = [
            'nom', 'prenom', 'email', 'username',
            'role',
            # Étudiant
            'matricule', 'filiere', 'niveau', 'departement',
            # Enseignant
            'grade', 'specialite',
            # Chef
            'bureau',
            # Justificatif
            'document_justificatif',
        ]
        widgets = {
            'nom':       forms.TextInput(attrs={'class': 'form-control'}),
            'prenom':    forms.TextInput(attrs={'class': 'form-control'}),
            'email':     forms.EmailInput(attrs={'class': 'form-control'}),
            'username':  forms.TextInput(attrs={'class': 'form-control',
                             'placeholder': 'jean.mbarga'}),
            'role':      forms.Select(attrs={
                             'class': 'form-select',
                             'onchange': 'afficherChamps(this.value)'
                         }),
            'matricule':  forms.TextInput(attrs={'class': 'form-control'}),
            'filiere':    forms.TextInput(attrs={'class': 'form-control'}),
            'niveau':     forms.Select(attrs={'class': 'form-select'}),
            'departement':forms.TextInput(attrs={'class': 'form-control'}),
            'grade':      forms.TextInput(attrs={'class': 'form-control'}),
            'specialite': forms.TextInput(attrs={'class': 'form-control'}),
            'bureau':     forms.TextInput(attrs={'class': 'form-control'}),
            'document_justificatif': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf,.jpg,.jpeg,.png'
            }),
        }
        labels = {
            'nom':        'Nom de famille',
            'prenom':     'Prénom',
            'email':      'Adresse email',
            'username':   "Nom d'utilisateur",
            'role':       'Je suis',
            'matricule':  'Numéro matricule',
            'filiere':    'Filière',
            'niveau':     'Niveau',
            'departement':'Département',
            'grade':      'Grade',
            'specialite': 'Spécialité',
            'bureau':     'Numéro de bureau',
            'document_justificatif': 'Document justificatif',
        }

    def clean_username(self):
        username = self.cleaned_data.get('username')
        # Vérifier que le username n'existe pas déjà
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError(
                "Ce nom d'utilisateur est déjà pris."
            )
        if DemandeInscription.objects.filter(
            username=username, statut='en_attente'
        ).exists():
            raise forms.ValidationError(
                "Une demande avec ce nom d'utilisateur est déjà en cours."
            )
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError(
                "Un compte avec cet email existe déjà."
            )
        return email

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('password')
        p2 = cleaned.get('password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError(
                "Les mots de passe ne correspondent pas."
            )
        return cleaned