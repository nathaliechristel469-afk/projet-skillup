# SkillUp

SkillUp est une plateforme de formation en ligne construite avec Flask. Elle permet aux eleves de suivre des cours adaptes a leur classe, de consulter differents types de ressources et de valider leurs connaissances grace aux quiz. Les administrateurs peuvent enrichir les cours avec des lecons et des ressources multimedia.

## Fonctionnalites

- Choix de la langue : francais, anglais, espagnol et chinois
- Inscription et connexion des utilisateurs
- Saisie de la classe de l'apprenant lors de l'inscription
- Affichage des cours selon la classe de l'apprenant
- Catalogue de cours avec filtrage par categorie
- Organisation des contenus : cours, chapitres et lecons
- Quiz par lecon et enregistrement des resultats
- Espace personnel pour consulter les resultats
- Creation d'un compte administrateur protegee par un code predefini
- Ajout de nouvelles lecons dans les chapitres existants
- Ajout de ressources aux trois niveaux suivants :
  - fin du cours
  - fin du chapitre
  - lecon
- Formats acceptes : PDF, JPG, JPEG, PNG, GIF, WEBP, MP4, WEBM et MOV
- Modification, remplacement et suppression des ressources par un administrateur

## Prerequis

- Python 3.10 ou version plus recente
- MySQL en fonctionnement
- Une base de donnees MySQL nommee `skillup`
- Un compte MySQL pouvant acceder a cette base

## Installation

Depuis le dossier du projet :

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Sur macOS ou Linux :

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Configuration

Le projet utilise le fichier `.env` :

```env
SECRET_KEY=change-this-secret-key
SKILLUP_ADMIN_PASSWORD=change-this-admin-setup-code
DATABASE_URL=mysql+pymysql://user:password@127.0.0.1/skillup
UPLOAD_MAX_MB=100
```

- `SECRET_KEY` protege les sessions et les formulaires CSRF.
- `SKILLUP_ADMIN_PASSWORD` est le code necessaire pour creer un compte admin.
- `DATABASE_URL` indique la connexion MySQL.
- `UPLOAD_MAX_MB` definit la taille maximale d'un fichier.

Le fichier `.env` ne doit pas etre partage ni versionne. Le code contient des valeurs de secours pour le developpement, mais il est recommande de renseigner toutes les variables dans `.env`.

## Lancement

Activez l'environnement virtuel puis executez :

```powershell
python app.py
```

L'application est accessible a l'adresse :

http://127.0.0.1:5000

## Creation d'un compte admin

1. Ouvrir `/admin/inscription`.
2. Saisir le nom et l'adresse email.
3. Saisir le code contenu dans `SKILLUP_ADMIN_PASSWORD`.
4. Definir le mot de passe personnel qui sera utilise pour les connexions quotidiennes.
5. Confirmer ce mot de passe.
6. Se connecter depuis `/connexion`.

Le code de creation et le mot de passe de connexion sont deux informations distinctes. Le code de creation ne remplace pas le mot de passe personnel.

## Gestion des cours par l'admin

Apres connexion avec un compte administrateur, ouvrir `/admin`.

### Ajouter une lecon

- Choisir un chapitre existant.
- Saisir le titre, le contenu et l'ordre de la lecon.
- Valider l'ajout.

### Associer un cours a une classe

- Ouvrir la section `Associer un cours a une classe` dans l'administration.
- Choisir le cours et saisir sa classe cible, par exemple `3e A`.
- Enregistrer la modification.

Un apprenant ne peut voir et ouvrir que les cours correspondant a sa classe. Les cours sans classe cible restent accessibles a tous les apprenants.

### Ajouter un media

- Choisir le cours.
- Choisir `Fin du cours` pour le rattacher au cours entier.
- Choisir un chapitre pour l'afficher a la fin de ce chapitre.
- Choisir une lecon pour le rattacher a cette lecon.
- Selectionner un PDF, une image ou une video.
- Valider l'ajout.

Les ressources rattachees a un cours sont affichees apres son programme. Les ressources rattachees a un chapitre sont affichees apres les lecons de ce chapitre.

### Modifier ou supprimer un media

La section de gestion des medias existants permet de :

- changer le cours, le chapitre ou la lecon de destination ;
- remplacer le fichier ;
- supprimer le fichier du stockage et son enregistrement en base.

## Structure principale

```text
app.py                 Routes Flask et logique applicative
models.py              Modeles SQLAlchemy
forms.py               Formulaires Flask-WTF
translation.py         Traductions de l'interface
templates/             Pages HTML
static/css/            Feuille de style
static/uploads/        Fichiers importes par les administrateurs
seed.py                Donnees initiales des cours
.env                   Configuration locale
requirements.txt       Dependances Python
```

## Base de donnees

Au demarrage, l'application cree les tables manquantes et met a niveau certaines colonnes necessaires aux comptes admin et aux medias. Les donnees existantes ne sont pas supprimees.

Pour charger les donnees de demonstration, executer :

```powershell
python seed.py
```

Attention : le script de seed supprime les cours, chapitres et lecons existants avant de recreer les donnees de demonstration.

## Securite

- Les mots de passe utilisateurs sont haches avant d'etre stockes.
- Les routes admin exigent une authentification et le role administrateur.
- Les extensions de fichiers sont limitees a une liste autorisee.
- Les fichiers sont renommes avec un nom aleatoire lors de l'upload.
- Le dossier `.env` et les uploads locaux sont exclus du versionnage par `.gitignore`.
- Pour un environnement de production, remplacer le code admin de demonstration et utiliser un serveur WSGI configure.
