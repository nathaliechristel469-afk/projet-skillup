from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed, FileRequired
from wtforms import StringField, PasswordField, SubmitField, SelectField, TextAreaField, IntegerField
from wtforms.validators import DataRequired, Email, Length, EqualTo, Optional


class InscriptionForm(FlaskForm):

    nom = StringField(
        'Nom complet',
        validators=[
            DataRequired(),
            Length(min=2, max=100)
        ]
    )

    email = StringField(
        'Adresse Email',
        validators=[
            DataRequired(),
            Email()
        ]
    )

    classe = StringField(
        'Classe',
        validators=[
            DataRequired(),
            Length(min=1, max=100)
        ]
    )

    mot_passe = PasswordField(
        'Mot de passe',
        validators=[
            DataRequired(),
            Length(min=6)
        ]
    )

    confirmation = PasswordField(
        'Confirmer le mot de passe',
        validators=[
            DataRequired(),
            EqualTo(
                'mot_passe',
                message='Les mots de passe ne correspondent pas.'
            )
        ]
    )

    submit = SubmitField(
        "S'inscrire"
    )


class ConnexionForm(FlaskForm):

    email = StringField(
        'Adresse Email',
        validators=[
            DataRequired(),
            Email()
        ]
    )

    mot_passe = PasswordField(
        'Mot de passe',
        validators=[
            DataRequired()
        ]
    )

    submit = SubmitField(
        'Se connecter'
    )


class InscriptionAdminForm(FlaskForm):

    nom = StringField('Nom complet', validators=[DataRequired(), Length(min=2, max=100)])
    email = StringField('Adresse Email', validators=[DataRequired(), Email()])
    mot_passe_admin = PasswordField('Code de création admin', validators=[DataRequired()])
    mot_passe = PasswordField('Votre mot de passe de connexion', validators=[DataRequired(), Length(min=5)])
    confirmation = PasswordField(
        'Confirmer votre mot de passe',
        validators=[DataRequired(), EqualTo('mot_passe', message='Les mots de passe ne correspondent pas.')]
    )
    submit = SubmitField("Créer le compte admin")


class UploadMediaForm(FlaskForm):

    cours_id = SelectField('Cours', coerce=int, validators=[DataRequired()])
    chapitre_id = SelectField('Chapitre (facultatif)', coerce=str, validators=[Optional()])
    lecon_id = SelectField('Leçon (facultatif)', coerce=str, validators=[Optional()])
    fichier = FileField(
        'Fichier',
        validators=[
            FileRequired(),
            FileAllowed(['pdf', 'png', 'jpg', 'jpeg', 'gif', 'webp', 'mp4', 'webm', 'mov'], 'Format non autorisé.')
        ]
    )
    submit = SubmitField('Ajouter le média')


class ModifierMediaForm(FlaskForm):

    cours_id = SelectField('Cours', coerce=int, validators=[DataRequired()])
    chapitre_id = SelectField('Chapitre (facultatif)', coerce=str, validators=[Optional()])
    lecon_id = SelectField('Leçon (facultatif)', coerce=str, validators=[Optional()])
    fichier = FileField(
        'Remplacer le fichier (facultatif)',
        validators=[
            Optional(),
            FileAllowed(['pdf', 'png', 'jpg', 'jpeg', 'gif', 'webp', 'mp4', 'webm', 'mov'], 'Format non autorisé.')
        ]
    )
    submit = SubmitField('Enregistrer les modifications')


class AjoutLeconForm(FlaskForm):

    chapitre_id = SelectField('Chapitre', coerce=int, validators=[DataRequired()])
    titre = StringField('Titre de la leçon', validators=[DataRequired(), Length(max=200)])
    contenu = TextAreaField('Contenu de la leçon', validators=[Optional()])
    ordre = IntegerField('Ordre', default=1, validators=[DataRequired()])
    submit = SubmitField('Ajouter la leçon')


class ClasseCoursForm(FlaskForm):

    cours_id = SelectField('Cours', coerce=int, validators=[DataRequired()])
    classe = StringField('Classe cible', validators=[Optional(), Length(max=100)])
    submit = SubmitField('Enregistrer la classe')