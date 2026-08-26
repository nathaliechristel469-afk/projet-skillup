from app import app
from models import db, Cours, Chapitre, Lecon


with app.app_context():

    # Supprimer les anciens cours
    Lecon.query.delete()
    Chapitre.query.delete()
    Cours.query.delete()

    # ==========================
    # FORMATION COUTURE
    # ==========================

    couture = Cours(
        titre="Formation Couture",
        categorie="Couture",
        description="Formation complète pour apprendre les bases et les techniques professionnelles de la couture."
    )

    db.session.add(couture)

    # Chapitre 1
    chapitre1 = Chapitre(
        titre="Introduction à la couture",
        cours=couture
    )

    db.session.add(chapitre1)

    # Leçon 1
    lecon1 = Lecon(
        titre="Définition et rôle de la couture",
        explication="""La couture est une technique qui consiste à assembler
des morceaux de tissu ou d'autres matières à l'aide d'un fil et d'une aiguille.
Elle permet de fabriquer, réparer et modifier des vêtements.""",
        exemple="""Une couturière peut transformer un morceau de tissu
en robe après avoir pris les mesures, préparé le patron, découpé le tissu
et assemblé les différentes pièces.""",
        question_quiz="Qu'est-ce que la couture ?",
        option_a="Une technique de cuisine",
        option_b="Une technique d'assemblage des matières textiles",
        option_c="Une technique de coiffure",
        reponse_correcte="B",
        chapitre=chapitre1
    )

    # Leçon 2
    lecon2 = Lecon(
        titre="Histoire et évolution de la couture",
        explication="""La couture existe depuis l'Antiquité. Les premiers humains
utilisaient des aiguilles fabriquées avec des os et des fibres naturelles.
Avec le temps, les outils ont évolué et la machine à coudre a permis
d'accélérer la fabrication des vêtements.""",
        exemple="Aujourd'hui, les couturiers utilisent des machines à coudre et des outils modernes.",
        question_quiz="Quel outil a permis d'accélérer la fabrication des vêtements ?",
        option_a="La machine à coudre",
        option_b="Le marteau",
        option_c="La casserole",
        reponse_correcte="A",
        chapitre=chapitre1
    )

    # Leçon 3
    lecon3 = Lecon(
        titre="Les différents métiers de la couture",
        explication="""Le secteur de la couture comprend plusieurs métiers.
Le styliste imagine les modèles, le modéliste prépare les patrons,
le couturier confectionne les vêtements et le retoucheur modifie ou répare
les vêtements existants.""",
        exemple="Un retoucheur peut raccourcir une robe ou remplacer une fermeture.",
        question_quiz="Quel professionnel imagine les modèles ?",
        option_a="Le styliste",
        option_b="Le mécanicien",
        option_c="Le serveur",
        reponse_correcte="A",
        chapitre=chapitre1
    )

    # Chapitre 2
    chapitre2 = Chapitre(
        titre="Matériel et outils de couture",
        cours=couture
    )

    db.session.add(chapitre2)

    lecon4 = Lecon(
        titre="Les outils de mesure",
        explication="""Le mètre ruban est l'un des principaux outils utilisés
en couture. Il permet de prendre les mesures du corps comme le tour de poitrine,
le tour de taille, le tour de hanches et la longueur d'un vêtement.""",
        exemple="Pour réaliser une jupe sur mesure, on peut mesurer le tour de taille et le tour de hanches.",
        question_quiz="Quel outil utilise-t-on principalement pour prendre les mesures du corps ?",
        option_a="Un marteau",
        option_b="Un mètre ruban",
        option_c="Une cuillère",
        reponse_correcte="B",
        chapitre=chapitre2
    )

    db.session.add_all([
        lecon1,
        lecon2,
        lecon3,
        lecon4
    ])

    db.session.commit()

    print("Base de données remplie avec succès !")