import os
import mimetypes
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, render_template, redirect, url_for, request, session, send_from_directory, flash
from sqlalchemy import inspect
from sqlalchemy.exc import OperationalError
from translation import traduction

from flask_login import (
    LoginManager,
    login_user,
    logout_user,
    login_required,
    current_user
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from models import (
    db,
    Utilisateur,
    Cours,
    Chapitre,
    Lecon,
    Quiz,
    ResultatQuiz,
    Media
)

from forms import (
    InscriptionForm,
    ConnexionForm,
    InscriptionAdminForm,
    UploadMediaForm,
    ModifierMediaForm,
    AjoutLeconForm
    , ClasseCoursForm
)


# =====================================================
# APPLICATION
# =====================================================

load_dotenv()

app = Flask(__name__)

app.config['SECRET_KEY'] = os.environ.get(
    'SECRET_KEY',
    'skillup_secret_key_2026'
)

app.config['ADMIN_SETUP_PASSWORD'] = os.environ.get(
    'SKILLUP_ADMIN_PASSWORD',
    'SkillUpAdmin2026!'
)

app.config['UPLOAD_FOLDER'] = os.path.join(
    app.root_path,
    'static',
    'uploads'
)

app.config['MAX_CONTENT_LENGTH'] = int(
    os.environ.get('UPLOAD_MAX_MB', '100')
) * 1024 * 1024

ALLOWED_MEDIA_TYPES = {'pdf', 'image', 'video'}
ALLOWED_EXTENSIONS = {
    'pdf': 'pdf',
    'png': 'image', 'jpg': 'image', 'jpeg': 'image', 'gif': 'image', 'webp': 'image',
    'mp4': 'video', 'webm': 'video', 'mov': 'video'
}

app.config['SQLALCHEMY_DATABASE_URI'] = (
    os.environ.get(
        'DATABASE_URL',
        'mysql+pymysql://root:@127.0.0.1/skillup'
    )
)

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)


def mettre_a_jour_schema():

    Path(app.config['UPLOAD_FOLDER']).mkdir(parents=True, exist_ok=True)

    db.create_all()

    with db.engine.begin() as connexion:

        colonnes = inspect(db.engine).get_columns('utilisateurs')

        if not any(colonne['name'] == 'is_admin' for colonne in colonnes):
            connexion.exec_driver_sql(
                'ALTER TABLE utilisateurs ADD COLUMN is_admin BOOLEAN NOT NULL DEFAULT FALSE'
            )

        utilisateurs_colonnes = inspect(db.engine).get_columns('utilisateurs')
        if 'classe' not in {colonne['name'] for colonne in utilisateurs_colonnes}:
            connexion.exec_driver_sql(
                "ALTER TABLE utilisateurs ADD COLUMN classe VARCHAR(100) NOT NULL DEFAULT ''"
            )

        cours_colonnes = inspect(db.engine).get_columns('cours')
        if 'classe' not in {colonne['name'] for colonne in cours_colonnes}:
            connexion.exec_driver_sql(
                'ALTER TABLE cours ADD COLUMN classe VARCHAR(100) NULL'
            )

        medias_colonnes = inspect(db.engine).get_columns('medias')
        noms_medias = {colonne['name'] for colonne in medias_colonnes}
        if 'cours_id' not in noms_medias:
            try:
                connexion.exec_driver_sql(
                    'ALTER TABLE medias ADD COLUMN cours_id INT NULL'
                )
                connexion.exec_driver_sql(
                    'ALTER TABLE medias ADD CONSTRAINT fk_medias_cours '
                    'FOREIGN KEY (cours_id) REFERENCES cours(id)'
                )
            except OperationalError:
                pass
        medias_colonnes = inspect(db.engine).get_columns('medias')
        if 'chapitre_id' not in {colonne['name'] for colonne in medias_colonnes}:
            connexion.exec_driver_sql(
                'ALTER TABLE medias ADD COLUMN chapitre_id INT NULL'
            )
            connexion.exec_driver_sql(
                'ALTER TABLE medias ADD CONSTRAINT fk_medias_chapitre '
                'FOREIGN KEY (chapitre_id) REFERENCES chapitres(id)'
            )
        if any(colonne['name'] == 'lecon_id' and not colonne['nullable'] for colonne in medias_colonnes):
            connexion.exec_driver_sql(
                'ALTER TABLE medias MODIFY COLUMN lecon_id INT NULL'
            )

with app.app_context():
    mettre_a_jour_schema()


# =====================================================
# LANGUES
# =====================================================

LANGUES = ['fr', 'en', 'es', 'zh']

@app.context_processor
def injecter_langue():

    langue = session.get('langue', 'fr')

    traductions = traduction.get(
        langue,
        traduction['fr']
    )

    def traduire(texte):

        return traductions.get(
            texte,
            texte
        )

    def texte_multilingue(objet, champ):

        if objet is None:
            return ''

        if langue == 'fr':
            valeur = getattr(
                objet,
                champ,
                None
            )
        else:
            champ_traduit = f"{champ}_{langue}"

            valeur = getattr(
                objet,
                champ_traduit,
                None
            )

            if not valeur:
                valeur = getattr(
                    objet,
                    champ,
                    ''
                )

        return valeur or ''

    return {
        'langue': langue,
        '_': traduire,
        'texte_multilingue': texte_multilingue
    }


# =====================================================
# CHOIX DE LA LANGUE
# =====================================================

@app.route(
    '/choisir-langue',
    methods=['GET', 'POST']
)
def choisir_langue():

    if request.method == 'POST':

        langue = request.form.get('langue')

        if langue in LANGUES:

            session['langue'] = langue

            return redirect(
                url_for('accueil')
            )

    return render_template(
        'choix_langue.html'
    )


# =====================================================
# CONNEXION UTILISATEUR
# =====================================================

login_manager = LoginManager()

login_manager.init_app(app)

login_manager.login_view = 'connexion'

login_manager.login_message = None


@login_manager.user_loader
def charger_utilisateur(user_id):

    return Utilisateur.query.get(int(user_id))


# =====================================================
# ACCUEIL
# =====================================================

@app.route('/')
def accueil():

    if 'langue' not in session:

        return redirect(
            url_for('choisir_langue')
        )

    categories_cours = (
        db.session.query(Cours)
        .order_by(Cours.categorie)
        .distinct(Cours.categorie)
        .all()
    )

    if current_user.is_authenticated and not current_user.is_admin:
        categories_cours = [
            item for item in categories_cours
            if item.classe in (None, current_user.classe)
        ]

    return render_template(
        'accueil.html',
        categories_cours=categories_cours
    )


# =====================================================
# INSCRIPTION
# =====================================================

@app.route(
    '/inscription',
    methods=['GET', 'POST']
)
def inscription():

    form = InscriptionForm()

    erreur = None

    if form.validate_on_submit():

        utilisateur_existant = (
            Utilisateur.query
            .filter_by(
                email=form.email.data
            )
            .first()
        )

        if utilisateur_existant:

            erreur = (
                "Cette adresse email est déjà utilisée. "
                "Veuillez vous connecter."
            )

            return render_template(
                'inscription.html',
                form=form,
                erreur=erreur
            )

        mot_passe_hache = generate_password_hash(
            form.mot_passe.data
        )

        nouvel_utilisateur = Utilisateur(
            nom=form.nom.data,
            email=form.email.data,
            mot_passe=mot_passe_hache,
            classe=form.classe.data.strip()
        )

        try:

            db.session.add(
                nouvel_utilisateur
            )

            db.session.commit()

        except Exception as erreur_base:

            db.session.rollback()

            print(
                "ERREUR BASE DE DONNEES :",
                erreur_base
            )

            erreur = (
                "Impossible de créer le compte. "
                "Vérifiez la base de données."
            )

            return render_template(
                'inscription.html',
                form=form,
                erreur=erreur
            )

        return redirect(
            url_for(
                'connexion',
                inscription='reussie'
            )
        )

    return render_template(
        'inscription.html',
        form=form,
        erreur=erreur
    )


# =====================================================
# CONNEXION
# =====================================================

@app.route(
    '/connexion',
    methods=['GET', 'POST']
)
def connexion():

    form = ConnexionForm()

    inscription_reussie = (
        request.args.get(
            'inscription'
        ) == 'reussie'
    )

    erreur_connexion = None

    if form.validate_on_submit():

        utilisateur = (
            Utilisateur.query
            .filter_by(
                email=form.email.data
            )
            .first()
        )

        if utilisateur:

            mot_passe_correct = (
                check_password_hash(
                    utilisateur.mot_passe,
                    form.mot_passe.data
                )
            )

            if mot_passe_correct:

                login_user(
                    utilisateur
                )

                destination = request.args.get('next')
                if destination and destination.startswith('/') and not destination.startswith('//'):
                    return redirect(destination)

                if utilisateur.is_admin:
                    return redirect(url_for('administration'))

                return redirect(
                    url_for('accueil')
                )

        erreur_connexion = (
            "Email ou mot de passe incorrect."
        )

    return render_template(
        'connexion.html',
        form=form,
        inscription_reussie=inscription_reussie,
        erreur_connexion=erreur_connexion
    )


@app.route('/admin/connexion')
def admin_connexion():

    logout_user()
    return redirect(url_for('connexion', next=url_for('administration')))


# =====================================================
# DECONNEXION
# =====================================================

@app.route('/deconnexion')
@login_required
def deconnexion():

    logout_user()

    return redirect(
        url_for('accueil')
    )


# =====================================================
# TOUS LES COURS
# =====================================================

@app.route('/cours')
def liste_cours():

    categorie_choisie = request.args.get(
        'categorie'
    )

    cours_visibles = Cours.query
    if current_user.is_authenticated and not current_user.is_admin:
        cours_visibles = cours_visibles.filter(
            (Cours.classe.is_(None)) | (Cours.classe == current_user.classe)
        )

    categories_cours = (
        db.session.query(Cours)
        .order_by(Cours.categorie)
        .distinct(Cours.categorie)
        .all()
    )

    if current_user.is_authenticated and not current_user.is_admin:
        categories_cours = [
            item for item in categories_cours
            if item.classe in (None, current_user.classe)
        ]

    if (
        categorie_choisie
        and categorie_choisie != 'Tous'
    ):

        cours = (
            cours_visibles
            .filter_by(
                categorie=categorie_choisie
            )
            .all()
        )

    else:

        cours = cours_visibles.all()

        categorie_choisie = 'Tous'

    return render_template(
        'cours_liste.html',
        cours=cours,
        categories=categories_cours,
        categorie_choisie=categorie_choisie
    )


# =====================================================
# DETAIL DU COURS
# =====================================================

@app.route(
    '/cours/<int:cours_id>'
)
def detail_cours(cours_id):

    cours = Cours.query.get_or_404(
        cours_id
    )

    if (current_user.is_authenticated
            and not current_user.is_admin
            and cours.classe not in (None, current_user.classe)):
        return ('Ce cours ne correspond pas à votre classe.', 403)

    return render_template(
        'cours_detail.html',
        cours=cours
    )


# =====================================================
# LEÇON + QUIZ
# =====================================================

@app.route(
    '/lecon/<int:lecon_id>',
    methods=['GET', 'POST']
)
@login_required
def voir_lecon(lecon_id):

    lecon = Lecon.query.get_or_404(
        lecon_id
    )

    chapitre = lecon.chapitre

    cours = chapitre.cours

    if (not current_user.is_admin
            and cours.classe not in (None, current_user.classe)):
        return ('Cette leçon ne correspond pas à votre classe.', 403)

    questions = (
        Quiz.query
        .filter_by(
            cours_id=cours.id,
            lecon_id=lecon.id
        )
        .all()
    )

    score = None

    quiz_envoye = False

    if request.method == 'POST':

        quiz_envoye = True

        score = 0

        for question in questions:

            reponse = request.form.get(
                f'question_{question.id}'
            )

            if reponse == question.bonne_reponse:

                score += 1

        total = len(questions)

        reussi = (
            total > 0
            and score == total
        )

        ancien_resultat = (
            ResultatQuiz.query
            .filter_by(
                utilisateur_id=current_user.id,
                lecon_id=lecon.id
            )
            .first()
        )

        if ancien_resultat:

            ancien_resultat.score = score

            ancien_resultat.reussi = reussi

        else:

            nouveau_resultat = ResultatQuiz(
                utilisateur_id=current_user.id,
                lecon_id=lecon.id,
                score=score,
                reussi=reussi
            )

            db.session.add(
                nouveau_resultat
            )

        db.session.commit()

        return redirect(
            url_for(
                'resultat_quiz',
                lecon_id=lecon.id
            )
        )

    # =================================================
    # LEÇON SUIVANTE
    # =================================================

    lecons_chapitre = chapitre.lecons

    index_actuel = next(
        (
            i
            for i, item in enumerate(
                lecons_chapitre
            )
            if item.id == lecon.id
        ),
        0
    )

    if (
        index_actuel + 1
        < len(lecons_chapitre)
    ):

        lecon_suivante = (
            lecons_chapitre[
                index_actuel + 1
            ]
        )

    else:

        lecon_suivante = None

    return render_template(
        'lecon.html',
        cours=cours,
        chapitre=chapitre,
        lecon=lecon,
        questions=questions,
        score=score,
        quiz_envoye=quiz_envoye,
        lecon_suivante=lecon_suivante
    )


# =====================================================
# MON ESPACE
# =====================================================

@app.route('/mon-espace')
@login_required
def mon_espace():

    resultats = (
        ResultatQuiz.query
        .filter_by(
            utilisateur_id=current_user.id
        )
        .order_by(
            ResultatQuiz.id.desc()
        )
        .all()
    )

    cours_progression = []
    resultats_reussis = {
        resultat.lecon_id
        for resultat in resultats
        if resultat.reussi
    }

    for cours in Cours.query.order_by(Cours.titre).all():
        lecons = [
            lecon
            for chapitre in cours.chapitres
            for lecon in chapitre.lecons
        ]
        lecons_terminees = [
            lecon
            for lecon in lecons
            if lecon.id in resultats_reussis
        ]
        prochaine_lecon = next(
            (lecon for lecon in lecons if lecon.id not in resultats_reussis),
            lecons[0] if lecons else None
        )
        pourcentage = round(
            len(lecons_terminees) / len(lecons) * 100
        ) if lecons else 0
        cours_progression.append({
            'cours': cours,
            'total_lecons': len(lecons),
            'lecons_terminees': len(lecons_terminees),
            'pourcentage': pourcentage,
            'prochaine_lecon': prochaine_lecon
        })

    return render_template(
        'mon_espace.html',
        resultats=resultats,
        cours_progression=cours_progression
    )


# =====================================================
# RESULTAT DU QUIZ
# =====================================================

@app.route(
    '/resultat-quiz/<int:lecon_id>'
)
@login_required
def resultat_quiz(lecon_id):

    lecon = Lecon.query.get_or_404(
        lecon_id
    )

    resultat = (
        ResultatQuiz.query
        .filter_by(
            utilisateur_id=current_user.id,
            lecon_id=lecon.id
        )
        .first()
    )

    if resultat is None:

        return redirect(
            url_for(
                'voir_lecon',
                lecon_id=lecon.id
            )
        )

    questions = (
        Quiz.query
        .filter_by(
            lecon_id=lecon.id
        )
        .all()
    )

    total = len(questions)

    return render_template(
        'quiz_resultat.html',
        lecon=lecon,
        resultat=resultat,
        total=total
    )


# =====================================================
# TEST
# =====================================================

@app.route('/test')
def test():

    return "SkillUp fonctionne correctement."


@app.route('/admin/inscription', methods=['GET', 'POST'])
def inscription_admin():

    form = InscriptionAdminForm()
    erreur = None

    if form.validate_on_submit():

        if form.mot_passe_admin.data != app.config['ADMIN_SETUP_PASSWORD']:
            erreur = 'Le mot de passe prédéfini est incorrect.'
        elif Utilisateur.query.filter_by(email=form.email.data).first():
            erreur = 'Cette adresse email est déjà utilisée.'
        else:
            administrateur = Utilisateur(
                nom=form.nom.data,
                email=form.email.data,
                mot_passe=generate_password_hash(form.mot_passe.data),
                is_admin=True
            )
            db.session.add(administrateur)
            db.session.commit()
            return redirect(url_for('connexion', inscription='reussie'))

    return render_template('inscription_admin.html', form=form, erreur=erreur)


def admin_requis():

    if not current_user.is_authenticated:
        return redirect(url_for('connexion'))

    if not current_user.is_admin:
        return render_template('admin_acces.html'), 403

    return None


@app.route('/admin')
@login_required
def administration():

    acces_refuse = admin_requis()
    if acces_refuse:
        return acces_refuse

    cours = Cours.query.order_by(Cours.titre).all()
    chapitres = Chapitre.query.order_by(Chapitre.cours_id, Chapitre.id).all()
    lecon_form = AjoutLeconForm()
    lecon_form.chapitre_id.choices = [(item.id, f'{item.cours.titre} - {item.titre}') for item in chapitres]
    media_form = UploadMediaForm()
    preparer_destination_media(media_form)
    classe_form = ClasseCoursForm()
    classe_form.cours_id.choices = [(item.id, item.titre) for item in cours]
    medias = Media.query.order_by(Media.id.desc()).all()
    modification_forms = []
    for media in medias:
        modification_form = ModifierMediaForm()
        preparer_destination_media(modification_form)
        modification_form.cours_id.data = media.cours_id
        modification_form.chapitre_id.data = str(media.chapitre_id) if media.chapitre_id else ''
        modification_form.lecon_id.data = str(media.lecon_id) if media.lecon_id else ''
        modification_forms.append(modification_form)
    return render_template(
        'administration.html',
        cours=cours,
        chapitres=chapitres,
        lecon_form=lecon_form,
        media_form=media_form,
        classe_form=classe_form,
        medias=medias,
        modification_forms=modification_forms
    )


@app.route('/admin/lecon', methods=['POST'])
@login_required
def ajouter_lecon():

    acces_refuse = admin_requis()
    if acces_refuse:
        return acces_refuse

    form = AjoutLeconForm()
    chapitres = Chapitre.query.order_by(Chapitre.cours_id, Chapitre.id).all()
    form.chapitre_id.choices = [(item.id, f'{item.cours.titre} - {item.titre}') for item in chapitres]

    if form.validate_on_submit():
        chapitre = Chapitre.query.get(form.chapitre_id.data)
        if chapitre is None:
            flash('Le chapitre sélectionné est invalide.', 'danger')
        else:
            db.session.add(Lecon(
                chapitre_id=chapitre.id,
                titre=form.titre.data,
                contenu=form.contenu.data,
                ordre=form.ordre.data
            ))
            db.session.commit()
            flash('Leçon ajoutée au cours.', 'success')
    else:
        flash('Vérifiez les informations de la leçon.', 'danger')

    return redirect(url_for('administration'))


@app.route('/admin/cours/classe', methods=['POST'])
@login_required
def modifier_classe_cours():

    acces_refuse = admin_requis()
    if acces_refuse:
        return acces_refuse

    cours = Cours.query.order_by(Cours.titre).all()
    form = ClasseCoursForm()
    form.cours_id.choices = [(item.id, item.titre) for item in cours]
    if form.validate_on_submit():
        cours_selectionne = Cours.query.get(form.cours_id.data)
        if cours_selectionne is None:
            flash('Le cours sélectionné est invalide.', 'danger')
        else:
            cours_selectionne.classe = form.classe.data.strip() or None
            db.session.commit()
            flash('Classe du cours mise à jour.', 'success')
    else:
        flash('Vérifiez la classe sélectionnée.', 'danger')
    return redirect(url_for('administration'))


@app.route('/admin/media', methods=['POST'])
@login_required
def ajouter_media():

    acces_refuse = admin_requis()
    if acces_refuse:
        return acces_refuse

    form = UploadMediaForm()
    cours = Cours.query.order_by(Cours.titre).all()
    form.cours_id.choices = [(item.id, item.titre) for item in cours]
    form.chapitre_id.choices = [('', 'Fin du cours')]
    for item in Chapitre.query.order_by(Chapitre.cours_id, Chapitre.id).all():
        form.chapitre_id.choices.append((str(item.id), f'{item.cours.titre} - {item.titre}'))
    form.lecon_id.choices = [('', 'Fin du cours')]
    for item in Lecon.query.join(Chapitre).order_by(Lecon.ordre).all():
        form.lecon_id.choices.append((str(item.id), f'{item.chapitre.cours.titre} - {item.titre}'))

    if form.validate_on_submit():
        fichier = form.fichier.data
        extension = fichier.filename.rsplit('.', 1)[-1].lower() if '.' in fichier.filename else ''
        type_media = ALLOWED_EXTENSIONS.get(extension)
        lecon_id = int(form.lecon_id.data) if form.lecon_id.data else None
        lecon = Lecon.query.get(lecon_id) if lecon_id else None
        chapitre_id = int(form.chapitre_id.data) if form.chapitre_id.data else None
        chapitre = Chapitre.query.get(chapitre_id) if chapitre_id else None
        destination_ok = (
            not type_media
            or (lecon_id and lecon is None)
            or (chapitre_id and chapitre is None)
            or (lecon and lecon.chapitre.cours.id != form.cours_id.data)
            or (chapitre and chapitre.cours_id != form.cours_id.data)
            or (lecon_id and chapitre_id and lecon.chapitre_id != chapitre_id)
        )
        if destination_ok:
            flash('Le fichier ou la destination sélectionnée est invalide.', 'danger')
        else:
            nom_fichier = f'{os.urandom(16).hex()}.{extension}'
            fichier.save(os.path.join(app.config['UPLOAD_FOLDER'], nom_fichier))
            db.session.add(Media(
                cours_id=form.cours_id.data,
                chapitre_id=chapitre_id,
                lecon_id=lecon_id,
                nom=fichier.filename,
                chemin=nom_fichier,
                type_media=type_media
            ))
            db.session.commit()
            flash('Média ajouté.', 'success')
    else:
        flash('Sélectionnez un fichier valide.', 'danger')

    return redirect(url_for('administration'))


def preparer_destination_media(form):

    cours = Cours.query.order_by(Cours.titre).all()
    form.cours_id.choices = [(item.id, item.titre) for item in cours]
    form.chapitre_id.choices = [('', 'Fin du cours')]
    for item in Chapitre.query.order_by(Chapitre.cours_id, Chapitre.id).all():
        form.chapitre_id.choices.append((str(item.id), f'{item.cours.titre} - {item.titre}'))
    form.lecon_id.choices = [('', 'Fin du cours')]
    for item in Lecon.query.join(Chapitre).order_by(Lecon.ordre).all():
        form.lecon_id.choices.append((str(item.id), f'{item.chapitre.cours.titre} - {item.titre}'))
    return cours


@app.route('/admin/media/<int:media_id>/modifier', methods=['POST'])
@login_required
def modifier_media(media_id):

    acces_refuse = admin_requis()
    if acces_refuse:
        return acces_refuse

    media = Media.query.get_or_404(media_id)
    form = ModifierMediaForm()
    preparer_destination_media(form)

    if form.validate_on_submit():
        lecon_id = int(form.lecon_id.data) if form.lecon_id.data else None
        lecon = Lecon.query.get(lecon_id) if lecon_id else None
        chapitre_id = int(form.chapitre_id.data) if form.chapitre_id.data else None
        chapitre = Chapitre.query.get(chapitre_id) if chapitre_id else None
        if ((lecon and lecon.chapitre.cours.id != form.cours_id.data)
            or (chapitre and chapitre.cours_id != form.cours_id.data)
            or (lecon and chapitre and lecon.chapitre_id != chapitre.id)):
            flash('La leçon ne correspond pas au cours sélectionné.', 'danger')
        else:
            fichier = form.fichier.data
            if fichier and fichier.filename:
                extension = fichier.filename.rsplit('.', 1)[-1].lower() if '.' in fichier.filename else ''
                type_media = ALLOWED_EXTENSIONS.get(extension)
                if not type_media:
                    flash('Format de fichier non autorisé.', 'danger')
                    return redirect(url_for('administration'))
                ancien_fichier = Path(app.config['UPLOAD_FOLDER']) / media.chemin
                if ancien_fichier.exists():
                    ancien_fichier.unlink()
                media.chemin = f'{os.urandom(16).hex()}.{extension}'
                media.nom = fichier.filename
                media.type_media = type_media
                fichier.save(Path(app.config['UPLOAD_FOLDER']) / media.chemin)
            media.cours_id = form.cours_id.data
            media.chapitre_id = chapitre_id
            media.lecon_id = lecon_id
            db.session.commit()
            flash('Média modifié.', 'success')
    else:
        flash('Les modifications sont invalides.', 'danger')

    return redirect(url_for('administration'))


@app.route('/admin/media/<int:media_id>/supprimer', methods=['POST'])
@login_required
def supprimer_media(media_id):

    acces_refuse = admin_requis()
    if acces_refuse:
        return acces_refuse

    media = Media.query.get_or_404(media_id)
    fichier = Path(app.config['UPLOAD_FOLDER']) / media.chemin
    if fichier.exists():
        fichier.unlink()
    db.session.delete(media)
    db.session.commit()
    flash('Média supprimé.', 'success')
    return redirect(url_for('administration'))


@app.route('/uploads/<path:nom_fichier>')
def media_fichier(nom_fichier):
    reponse = send_from_directory(
        app.config['UPLOAD_FOLDER'],
        nom_fichier,
        conditional=True
    )
    type_mime = mimetypes.guess_type(nom_fichier)[0]
    if type_mime:
        reponse.headers['Content-Type'] = type_mime
    return reponse


@app.context_processor
def injecter_outils_media():

    def mime_media(nom_fichier):
        return mimetypes.guess_type(nom_fichier)[0] or 'application/octet-stream'

    return {'mime_media': mime_media}


# =====================================================
# LANCEMENT
# =====================================================

if __name__ == '__main__':

    app.run(
        debug=True,
        host='127.0.0.1',
        port=5000
    )