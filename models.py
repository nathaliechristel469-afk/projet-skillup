from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()


# =====================================================
# UTILISATEUR
# =====================================================

class Utilisateur(db.Model, UserMixin):
    __tablename__ = 'utilisateurs'

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    nom = db.Column(
        db.String(100),
        nullable=False
    )

    email = db.Column(
        db.String(150),
        nullable=False,
        unique=True
    )

    mot_passe = db.Column(
        db.String(255),
        nullable=False
    )

    classe = db.Column(
        db.String(100),
        nullable=False,
        default=''
    )

    is_admin = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    resultats = db.relationship(
        'ResultatQuiz',
        backref='utilisateur',
        cascade='all, delete-orphan'
    )


# =====================================================
# COURS
# =====================================================

class Cours(db.Model):
    __tablename__ = 'cours'

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    # Français : champs actuels
    titre = db.Column(
        db.String(150),
        nullable=False
    )

    categorie = db.Column(
        db.String(100),
        nullable=False
    )

    description = db.Column(
        db.Text
    )

    classe = db.Column(
        db.String(100),
        nullable=True
    )

    # Anglais
    titre_en = db.Column(
        db.String(150)
    )

    categorie_en = db.Column(
        db.String(100)
    )

    description_en = db.Column(
        db.Text
    )

    # Espagnol
    titre_es = db.Column(
        db.String(150)
    )

    categorie_es = db.Column(
        db.String(100)
    )

    description_es = db.Column(
        db.Text
    )

    # Chinois
    titre_zh = db.Column(
        db.String(150)
    )

    categorie_zh = db.Column(
        db.String(100)
    )

    description_zh = db.Column(
        db.Text
    )

    chapitres = db.relationship(
        'Chapitre',
        backref='cours',
        order_by='Chapitre.id',
        cascade='all, delete-orphan'
    )

    medias = db.relationship(
        'Media',
        backref='cours',
        order_by='Media.id',
        cascade='all, delete-orphan'
    )


# =====================================================
# CHAPITRE
# =====================================================

class Chapitre(db.Model):
    __tablename__ = 'chapitres'

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    cours_id = db.Column(
        db.Integer,
        db.ForeignKey('cours.id'),
        nullable=False
    )

    # Français
    titre = db.Column(
        db.String(200),
        nullable=False
    )

    # Anglais
    titre_en = db.Column(
        db.String(200)
    )

    # Espagnol
    titre_es = db.Column(
        db.String(200)
    )

    # Chinois
    titre_zh = db.Column(
        db.String(200)
    )

    lecons = db.relationship(
        'Lecon',
        backref='chapitre',
        order_by='Lecon.ordre',
        cascade='all, delete-orphan'
    )

    medias = db.relationship(
        'Media',
        backref='chapitre',
        order_by='Media.id',
        cascade='all, delete-orphan'
    )


# =====================================================
# LEÇON
# =====================================================

class Lecon(db.Model):
    __tablename__ = 'lecons'

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    chapitre_id = db.Column(
        db.Integer,
        db.ForeignKey('chapitres.id'),
        nullable=False
    )

    # Français
    titre = db.Column(
        db.String(200),
        nullable=False
    )

    contenu = db.Column(
        db.Text
    )

    # Anglais
    titre_en = db.Column(
        db.String(200)
    )

    contenu_en = db.Column(
        db.Text
    )

    # Espagnol
    titre_es = db.Column(
        db.String(200)
    )

    contenu_es = db.Column(
        db.Text
    )

    # Chinois
    titre_zh = db.Column(
        db.String(200)
    )

    contenu_zh = db.Column(
        db.Text
    )

    ordre = db.Column(
        db.Integer,
        default=1
    )

    quiz = db.relationship(
        'Quiz',
        backref='lecon',
        cascade='all, delete-orphan'
    )

    medias = db.relationship(
        'Media',
        backref='lecon',
        order_by='Media.id',
        cascade='all, delete-orphan'
    )


class Media(db.Model):
    __tablename__ = 'medias'

    id = db.Column(db.Integer, primary_key=True)

    cours_id = db.Column(
        db.Integer,
        db.ForeignKey('cours.id'),
        nullable=True
    )

    chapitre_id = db.Column(
        db.Integer,
        db.ForeignKey('chapitres.id'),
        nullable=True
    )

    lecon_id = db.Column(
        db.Integer,
        db.ForeignKey('lecons.id'),
        nullable=True
    )

    nom = db.Column(db.String(255), nullable=False)
    chemin = db.Column(db.String(500), nullable=False)
    type_media = db.Column(db.String(20), nullable=False)


# =====================================================
# QUIZ
# =====================================================

class Quiz(db.Model):
    __tablename__ = 'quiz'

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    cours_id = db.Column(
        db.Integer,
        db.ForeignKey('cours.id'),
        nullable=False
    )

    lecon_id = db.Column(
        db.Integer,
        db.ForeignKey('lecons.id'),
        nullable=False
    )

    # Français
    question = db.Column(
        db.Text,
        nullable=False
    )

    reponse_a = db.Column(
        db.String(255),
        nullable=False
    )

    reponse_b = db.Column(
        db.String(255),
        nullable=False
    )

    reponse_c = db.Column(
        db.String(255),
        nullable=False
    )

    bonne_reponse = db.Column(
        db.String(1),
        nullable=False
    )

    # Anglais
    question_en = db.Column(
        db.Text
    )

    reponse_a_en = db.Column(
        db.String(255)
    )

    reponse_b_en = db.Column(
        db.String(255)
    )

    reponse_c_en = db.Column(
        db.String(255)
    )

    # Espagnol
    question_es = db.Column(
        db.Text
    )

    reponse_a_es = db.Column(
        db.String(255)
    )

    reponse_b_es = db.Column(
        db.String(255)
    )

    reponse_c_es = db.Column(
        db.String(255)
    )

    # Chinois
    question_zh = db.Column(
        db.Text
    )

    reponse_a_zh = db.Column(
        db.String(255)
    )

    reponse_b_zh = db.Column(
        db.String(255)
    )

    reponse_c_zh = db.Column(
        db.String(255)
    )


# =====================================================
# RESULTAT QUIZ
# =====================================================

class ResultatQuiz(db.Model):
    __tablename__ = 'resultats_quiz'

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    utilisateur_id = db.Column(
        db.Integer,
        db.ForeignKey('utilisateurs.id'),
        nullable=False
    )

    lecon_id = db.Column(
        db.Integer,
        db.ForeignKey('lecons.id'),
        nullable=False
    )

    lecon = db.relationship(
        'Lecon',
        foreign_keys=[lecon_id]
    )

    reussi = db.Column(
        db.Boolean,
        default=False
    )

    score = db.Column(
        db.Integer,
        default=0
    )