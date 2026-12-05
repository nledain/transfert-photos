
from pathlib import Path
from datetime import date, datetime
import shutil

from config import (
    extensions_photos,
    extensions_videos,
    destination_par_defaut
)
from config_local import bibli_perso, racine
racine=Path(racine)

# ==================================================
# CONFIGURATION
# ==================================================

# Fichier contenant les chemins des médias à envoyer
FICHIER_SUIVI = racine / "medias_a_envoyer.txt"

# Dossier temporaire contenant les copies des médias
DOSSIER_TEMPORAIRE = racine / "TransfertTelephoneTemp"

# Archive ZIP destinée à WeTransfer
ARCHIVE_TEMPORAIRE = racine / "medias_a_envoyer.zip"

# Extensions prises en compte
EXTENSIONS_MEDIA = {
    extension.lower()
    for extension in extensions_photos | extensions_videos
}

# Correspondance des noms de mois avec leur numéro
MOIS = {
    "janvier": 1,
    "février": 2,
    "fevrier": 2,
    "mars": 3,
    "avril": 4,
    "mai": 5,
    "juin": 6,
    "juillet": 7,
    "août": 8,
    "aout": 8,
    "septembre": 9,
    "octobre": 10,
    "novembre": 11,
    "décembre": 12,
    "decembre": 12
}


# ==================================================
# GESTION DU FICHIER DE SUIVI
# ==================================================

def lire_medias_a_envoyer():
    """
    Lit le fichier de suivi et renvoie les chemins enregistrés.
    """

    if not FICHIER_SUIVI.exists():
        return []

    chemins = []

    with open(FICHIER_SUIVI, "r", encoding="utf-8") as fichier:
        for ligne in fichier:
            chemin = ligne.strip()

            if chemin:
                chemins.append(Path(chemin))

    return chemins


def enregistrer_media_a_envoyer(chemin_media):
    """
    Ajoute un média au fichier de suivi.

    Le chemin est ajouté uniquement si :
    - le fichier existe ;
    - il n'est pas déjà présent dans le suivi.

    L'ajout invalide une éventuelle ancienne archive.
    """

    chemin_media = Path(chemin_media).resolve()

    if not chemin_media.is_file():
        print(f"Média introuvable, non ajouté au suivi : {chemin_media}")
        return False

    chemins_existants = {
        str(chemin.resolve()).casefold()
        for chemin in lire_medias_a_envoyer()
    }

    if str(chemin_media).casefold() in chemins_existants:
        return False

    FICHIER_SUIVI.parent.mkdir(parents=True, exist_ok=True)

    with open(FICHIER_SUIVI, "a", encoding="utf-8") as fichier:
        fichier.write(str(chemin_media) + "\n")

    # Une nouvelle entrée rend l'ancienne archive obsolète
    if ARCHIVE_TEMPORAIRE.exists():
        ARCHIVE_TEMPORAIRE.unlink()

    return True


# ==================================================
# PRÉPARATION DU DOSSIER TEMPORAIRE ET DU ZIP
# ==================================================

def preparer_transfert_telephone(bibliotheque=bibli_perso):
    """
    Prépare les médias enregistrés dans le fichier de suivi.

    - Vérifie que chaque fichier existe.
    - Vérifie qu'il appartient à la bibliothèque.
    - Le copie dans le dossier temporaire.
    - Conserve l'arborescence de la bibliothèque.
    - Crée une archive ZIP uniquement si toutes les copies
      ont réussi.

    Ne vide jamais le fichier de suivi.
    """

    bibliotheque = Path(bibliotheque).resolve()
    chemins = lire_medias_a_envoyer()

    if not chemins:
        print("Aucun média n'est actuellement à envoyer.")
        return None

    # Supprimer une ancienne préparation
    if ARCHIVE_TEMPORAIRE.exists():
        ARCHIVE_TEMPORAIRE.unlink()

    if DOSSIER_TEMPORAIRE.exists():
        shutil.rmtree(DOSSIER_TEMPORAIRE)

    DOSSIER_TEMPORAIRE.mkdir(parents=True)

    copies = 0
    erreurs = []

    for chemin in chemins:

        chemin = chemin.resolve()

        if not chemin.is_file():
            print(f"Média introuvable : {chemin}")
            erreurs.append(chemin)
            continue

        # Vérifier que le média appartient à la bibliothèque
        try:
            chemin_relatif = chemin.relative_to(bibliotheque)
        except ValueError:
            print(f"Chemin situé en dehors de la bibliothèque : {chemin}")
            erreurs.append(chemin)
            continue

        destination = DOSSIER_TEMPORAIRE / chemin_relatif
        destination.parent.mkdir(parents=True, exist_ok=True)

        try:
            shutil.copy2(chemin, destination)
            copies += 1

        except Exception as erreur:
            print(f"Erreur de copie pour {chemin} : {erreur}")
            erreurs.append(chemin)

    # Ne pas créer d'archive incomplète
    if erreurs:
        print("\nPréparation incomplète.")
        print(f"Médias copiés : {copies}")
        print(f"Médias en erreur : {len(erreurs)}")
        print("Aucune archive ne sera créée.")
        print("Le fichier de suivi est conservé.")
        return None

    if copies == 0:
        print("Aucun média n'a pu être préparé.")
        return None

    # Création de l'archive ZIP
    archive = shutil.make_archive(
        str(ARCHIVE_TEMPORAIRE.with_suffix("")),
        "zip",
        root_dir=DOSSIER_TEMPORAIRE
    )

    print("\nPréparation terminée.")
    print(f"Médias copiés : {copies}")
    print(f"Archive prête pour WeTransfer : {archive}")

    return archive


# ==================================================
# INITIALISATION : PREMIÈRE UTILISATION
# ==================================================

def initialiser_medias_depuis_date(date_min, bibliotheque=bibli_perso):
    """
    Première initialisation du système.

    Parcourt la bibliothèque et ajoute au suivi les médias
    dont l'année/mois dans l'arborescence est postérieure
    ou égale à la date indiquée.

    Structure attendue :
        Bibliothèque/
            2010/
                janvier/
                    IMG_001.jpg
                février/
                    IMG_002.jpg
            2011/
                mars/
                    IMG_003.jpg

    date_min peut être une chaîne AAAA-MM-JJ,
    un objet date ou un objet datetime.

    Attention : l'arborescence ne conserve que l'année et le mois.
    Le jour indiqué dans date_min ne peut donc pas être comparé.
    """

    bibliotheque = Path(bibliotheque).resolve()

    if not bibliotheque.is_dir():
        print(f"Bibliothèque introuvable : {bibliotheque}")
        return None

    # Conversion de la date saisie
    if isinstance(date_min, str):
        try:
            date_min = date.fromisoformat(date_min)
        except ValueError:
            print("Format de date incorrect. Utilise AAAA-MM-JJ.")
            return None

    if isinstance(date_min, datetime):
        date_limite = date_min.date()

    elif isinstance(date_min, date):
        date_limite = date_min

    else:
        print("Type de date incorrect.")
        return None

    ajoutes = 0
    ignores = 0

    print("\nAnalyse de l'arborescence de la bibliothèque...")

    for fichier in bibliotheque.rglob("*"):

        if not fichier.is_file():
            continue

        if fichier.suffix.lower() not in EXTENSIONS_MEDIA:
            continue

        try:
            chemin_relatif = fichier.relative_to(bibliotheque)

            # Structure attendue : année / mois / fichier
            if len(chemin_relatif.parts) < 3:
                ignores += 1
                continue

            annee_dossier = int(chemin_relatif.parts[0])

            mois_dossier = MOIS.get(
                chemin_relatif.parts[1].casefold()
            )

            if mois_dossier is None:
                ignores += 1
                continue

            # Vérification de la validité de l'année et du mois
            date_classement = date(
                annee_dossier,
                mois_dossier,
                1
            )

        except (ValueError, TypeError):
            ignores += 1
            continue

        # Comparaison année/mois avec la date demandée
        if date_classement.year > date_limite.year:
            selectionne = True

        elif date_classement.year == date_limite.year:
            selectionne = date_classement.month >= date_limite.month

        else:
            selectionne = False

        if selectionne:
            if enregistrer_media_a_envoyer(fichier):
                ajoutes += 1

    print("\nInitialisation terminée.")
    print(f"Nouveaux médias ajoutés au suivi : {ajoutes}")
    print(f"Médias ignorés (arborescence non reconnue) : {ignores}")

    # Préparation à partir du fichier de suivi complet
    return preparer_transfert_telephone(bibliotheque)


# ==================================================
# VALIDATION APRÈS LE TRANSFERT VERS LE TÉLÉPHONE
# ==================================================

def valider_transfert_telephone():
    """
    Demande une confirmation manuelle avant de :
    - vider le fichier de suivi ;
    - supprimer le dossier temporaire ;
    - supprimer l'archive ZIP.

    Une archive doit exister pour autoriser la validation.
    """

    chemins = lire_medias_a_envoyer()

    if not chemins:
        print("Le fichier de suivi est déjà vide.")
        return

    if not ARCHIVE_TEMPORAIRE.is_file():
        print("Aucune archive valide n'a été préparée.")
        print("Impossible de valider le transfert.")
        return

    print(f"{len(chemins)} chemins sont actuellement enregistrés.")

    confirmation = input(
        "\nAs-tu bien téléchargé et récupéré tous les médias "
        "sur ton téléphone ? (oui/non) : "
    ).strip().lower()

    if confirmation not in {"oui", "o"}:
        print("Validation annulée. Le suivi est conservé.")
        return

    # Vider le fichier de suivi
    FICHIER_SUIVI.parent.mkdir(parents=True, exist_ok=True)
    FICHIER_SUIVI.write_text("", encoding="utf-8")

    # Supprimer le dossier temporaire
    if DOSSIER_TEMPORAIRE.exists():
        shutil.rmtree(DOSSIER_TEMPORAIRE)

    # Supprimer l'archive
    ARCHIVE_TEMPORAIRE.unlink()

    print("\nTransfert validé.")
    print("Le fichier de suivi et les éléments temporaires ont été nettoyés.")


# ==================================================
# LANCEMENT AUTONOME DU MODULE
# ==================================================

if __name__ == "__main__":

    print("\n=== TRANSFERT DES MÉDIAS VERS LE TÉLÉPHONE ===")
    print("1 - Première initialisation depuis une date")
    print("2 - Préparer les nouveaux médias enregistrés")
    print("3 - Valider un transfert déjà effectué")

    choix = input("\nChoix : ").strip()

    if choix == "1":

        date_saisie = input(
            "Date minimale (AAAA-MM-JJ) : "
        ).strip()

        initialiser_medias_depuis_date(date_saisie)

    elif choix == "2":

        preparer_transfert_telephone()

    elif choix == "3":

        valider_transfert_telephone()

    else:
        print("Choix invalide.")
