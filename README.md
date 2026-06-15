# 📝 GestionRequetes (V1.1.0)
> **Plateforme universitaire dématérialisée de gestion et d'aiguillage des requêtes académiques.**

L'application **GestionRequetes** est une solution web développée avec **Django** permettant de centraliser, tracer et accélérer le traitement des requêtes et réclamations des étudiants au sein de l'**École Nationale Supérieure Polytechnique de Maroua (ENSPM)**.

---

## 📸 Aperçu de l'Interface (Captures d'écran)

*Pour afficher vos images, ajoutez vos captures d'écran dans un dossier nommé `screenshots` à la racine de votre projet GitHub et nommez-les correctement.*

### 1. Page de Connexion & Inscription
L'accès est sécurisé et segmenté par rôles. Les nouveaux comptes sont soumis à une validation par l'administrateur.
![Mire de Connexion](./screenshots/connexion.png)

### 2. Tableau de Bord Étudiant
Interface intuitive permettant de suivre en temps réel l'avancement et le statut de chaque demande soumise.
![Espace Étudiant](./screenshots/dashboard_etudiant.png)

### 3. Espace d'Instruction Hiérarchique (Chef de Département)
Le guichet unique du Chef de Département permettant d'apporter une réponse directe ou de déléguer l'instruction technique.
![Espace Chef de Département](./screenshots/traitement_chef.png)

---

## 🎯 Fonctionnalités Clés

- **Système Multi-Rôles Strict** : Prise en charge de 4 profils distincts (*Étudiant, Chef de Département, Enseignant/Directeur, Administrateur*).
- **Workflow d'Aiguillage Automatique** : Les demandes sont orientées immédiatement vers le département d'attache de l'étudiant.
- **Circuit de Délégation Métier** : Possibilité pour un Chef de Département de déléguer l'évaluation d'une note ou d'une pièce à un enseignant tiers.
- **Module Spécifique « Fiche ENSPM »** : Formulaire dédié et normé pour les réclamations de notes d'examens, CC, TP et TPE.
- **Espace Collaboratif** : Fil de discussion (commentaires filaires) sous chaque requête pour fluidifier l'échange d'informations.
- **Gestion des Pièces Jointes** : Téléversement sécurisé des documents justificatifs.

---

## 📂 Architecture du Projet

```text
GestionRequetes/
├── gestion_requetes/     # Configuration globale du projet Django
├── requetes/             # Application métier (Modèles ORM, Vues, Formulaires)
│   ├── models.py         # Définition des profils et de l'objet RequeteENSPM
│   ├── views.py          # Logique métier et routage dynamique
│   └── urls.py           # Cartographie des routes de l'application
├── static/               # Actifs statiques de l'interface (CSS, JS)
├── media/                # Stockage des fichiers téléversés (Fiches, Justificatifs)
└── templates/            # Interfaces utilisateur au format HTML Django
