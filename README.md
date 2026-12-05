# Transfert de photos et vidéos

## Présentation

Ce projet Python permet de gérer le transfert de photos et de vidéos entre un PC et différents appareils, notamment un iPhone.

Il propose deux fonctionnalités principales :

- **Appareil vers PC** : récupération des photos et vidéos depuis un appareil ou un dossier source, détection des doublons et organisation chronologique dans une bibliothèque locale.
- **PC vers iPhone** : constitution d'une liste des médias présents sur le PC mais à envoyer vers le téléphone, création d'un dossier temporaire et d'une archive ZIP, puis transfert manuel vers l'iPhone via WeTransfer.

L'objectif est de centraliser les médias sur le PC, d'éviter les copies inutiles et de faciliter la synchronisation avec un téléphone sans dépendre directement d'iCloud.

Le projet est personnel et sert également à travailler sur la manipulation de fichiers, la gestion des métadonnées et l'organisation d'un programme Python en plusieurs modules.

## Fonctionnalités

### 1. Transfert depuis un appareil vers le PC

- Détection des sources disponibles ou sélection d'un dossier source.
- Sélection des photos, des vidéos ou des deux.
- Recherche des fichiers déjà présents dans la destination.
- Détection des doublons et comparaison du contenu lorsque cela est nécessaire.
- Copie des nouveaux fichiers et gestion des conflits de noms.
- Récupération des dates des médias à partir des métadonnées lorsqu'elles sont disponibles.
- Organisation chronologique des médias dans une arborescence par année et par mois.
- Affichage d'un bilan du transfert, avec les fichiers traités et les éventuelles erreurs.

### 2. Gestion spécifique de l'iPhone

Le projet utilise l'explorateur Windows (Shell) pour accéder au stockage de l'iPhone lorsqu'il est connecté en USB.

Cette fonctionnalité permet notamment :

- De parcourir les dossiers accessibles sur l'iPhone.
- D'identifier les photos et vidéos compatibles.
- De récupérer les fichiers sur le PC.
- De gérer les copies temporaires nécessaires à la récupération des fichiers depuis le stockage du téléphone.

L'accès à l'iPhone dépend des autorisations Windows et de la disponibilité des fichiers sur l'appareil. Les médias uniquement présents dans iCloud et non téléchargés localement sur l'iPhone peuvent ne pas être accessibles.

### 3. Préparation du transfert du PC vers l'iPhone

Le projet dispose d'un système de suivi des médias à envoyer vers le téléphone.

Lorsqu'un média est ajouté à la bibliothèque du PC, son chemin final est enregistré dans un fichier de suivi (`medias_a_envoyer.txt`).

Ce mécanisme permet de conserver la liste des médias à envoyer, même après fermeture du programme.

Le module `suivi_telephone.py` propose plusieurs opérations :

- **Initialisation** : lors de la première utilisation, parcourir la bibliothèque et ajouter tous les médias dont le dossier année/mois est postérieur ou égal à une date donnée.
- **Préparation du transfert** : copier les médias suivis dans un dossier temporaire, en conservant leur organisation chronologique, puis créer une archive ZIP.
- **Validation** : après téléchargement des médias sur l'iPhone, demander une confirmation avant de vider le fichier de suivi et de supprimer les fichiers temporaires.

Le transfert vers l'iPhone reste manuel : l'archive ZIP doit être envoyée via WeTransfer, téléchargée sur le téléphone, puis les médias doivent être récupérés dans la galerie.

**Important concernant les dates :** l'initialisation se base sur l'année et le mois des dossiers de la bibliothèque, et non sur la date de modification des fichiers. Comme l'organisation ne conserve pas le jour dans le nom des dossiers, une date comme `2020-06-15` sélectionne tous les médias du mois de juin 2020 et des mois suivants.

## Extensions prises en charge

Les extensions sont définies dans `config.py`.

Les formats actuellement pris en charge sont :

- Photos :     ".jpg", ".jpeg", ".png", ".jfif",".heic", ".heif", ".tif", ".tiff", ".dng", ".gif" (ainsi que les formats supplémentaires configurés pour l'iPhone).
- Vidéos : `.mp4`, `.mov`, `.avi`, `.mkv` (ainsi que les formats supplémentaires configurés pour l'iPhone).

Certaines fonctionnalités dépendent des métadonnées présentes dans les fichiers. Si aucune date exploitable n'est trouvée, le programme peut utiliser la date de modification du fichier pour organiser le média.

## Organisation du projet

```text
transfert-photos/
├── main.py
├── config.py
├── config_local.py             # Configuration locale, non versionnée
├── sources.py
├── medias.py
├── transfert.py
├── iphone.py
├── suivi_telephone.py
├── requirements.txt
├── README.md
├── .gitignore
└── tests/
    ├── source_test/
    └── destination_test/
```

Les différents modules ont chacun un rôle :

- `main.py` : point d'entrée du programme et déroulement du transfert classique.
- `config.py` : extensions prises en charge, destination par défaut et configuration d'ExifTool.
- `sources.py` : détection et recherche des sources contenant des médias.
- `medias.py` : traitement des médias et récupération de leurs dates.
- `transfert.py` : détection des nouveaux fichiers, copie et organisation dans la destination.
- `iphone.py` : connexion au stockage de l'iPhone et récupération de ses médias via Windows Shell.
- `suivi_telephone.py` : suivi des médias à envoyer vers l'iPhone, préparation du dossier temporaire et création de l'archive ZIP.
- `tests/` : fichiers d'exemple pour essayer le programme sans utiliser directement ses propres photos.

Le fichier `medias_a_envoyer.txt`, le dossier temporaire et l'archive ZIP sont créés pendant l'utilisation. Ils ne font pas partie du code source et sont ignorés par Git.

## Installation

Le projet nécessite Python et les dépendances indiquées dans `requirements.txt`.

### 1. Récupérer le projet

```bash
git clone https://github.com/nledain/transfert-photos.git
cd transfert-photos
```

### 2. Installer les dépendances

Il est recommandé d'utiliser un environnement virtuel pour isoler les dépendances du projet.

```bash
python -m venv .venv
```

Sous Windows :

```powershell
.venv\Scripts\activate
```

Installer ensuite les dépendances :

```bash
python -m pip install -r requirements.txt
```

Si le projet utilise des bibliothèques nécessitant Windows, notamment `pywin32` pour l'accès à l'iPhone, l'exécution doit se faire sous Windows.

## Configuration

### Configuration générale

Le fichier `config.py` contient notamment :

- Les extensions de photos et de vidéos prises en charge.
- Le chemin de destination par défaut.
- La configuration permettant de retrouver ExifTool.

Par défaut, la bibliothèque est créée dans :

```text
C:\Users\NomUtilisateur\TransfertPhotos
```

Ce chemin peut être modifié dans `config.py`.

### Configuration d'ExifTool

ExifTool est un outil externe utilisé pour lire certaines métadonnées, notamment celles des vidéos. Il n'est pas installé par `pip`.

Télécharger la version Windows depuis le site officiel :

https://exiftool.org/install.html

Le chemin vers l'exécutable peut être renseigné localement dans un fichier `config_local.py`, placé à la racine du projet :

```python
CHEMIN_EXIFTOOL = r"C:\chemin\vers\exiftool.exe"
```

Ce fichier est ignoré par Git car son contenu dépend de la configuration de chaque utilisateur.

Il est possible de créer un fichier `config_local.example.py` pour présenter un exemple de configuration sans partager son chemin personnel.

## Utilisation

### 1. Transfert depuis un appareil vers le PC

Lancer le programme principal :

```bash
python main.py
```

Suivre les indications affichées dans le terminal :

1. Choisir les sources à parcourir ou sélectionner un dossier.
2. Choisir les types de médias à récupérer.
3. Définir la destination.
4. Choisir si les médias doivent être organisés dans la destination.
5. Sélectionner le mode de rangement proposé.

Le programme recherche les médias, traite les doublons, copie les nouveaux fichiers et affiche un bilan.

Pour récupérer les médias d'un iPhone, le téléphone doit être connecté en USB et autorisé à accéder aux données depuis Windows. Le stockage de l'iPhone doit être accessible dans l'explorateur Windows.

### 2. Préparer un transfert du PC vers l'iPhone

Le suivi des médias et la création de l'archive sont gérés séparément par `suivi_telephone.py`.

Lancer :

```bash
python suivi_telephone.py
```

Un menu permet de choisir entre les différentes opérations.

#### Première utilisation : initialiser le suivi

Lors de la première utilisation, il faut définir une date à partir de laquelle les médias de la bibliothèque doivent être envoyés vers le téléphone.

Le programme parcourt la bibliothèque et sélectionne les médias en fonction de leur dossier année/mois.

Saisir une date au format :

```text
AAAA-MM-JJ
```

Tous les médias dont le dossier année/mois est supérieur ou égal au mois indiqué sont ajoutés au fichier de suivi.

#### Préparer une archive ZIP

Cette opération récupère les chemins enregistrés dans `medias_a_envoyer.txt`.

Le programme :

1. Crée un dossier temporaire.
2. Copie les médias suivis dans ce dossier en conservant leur organisation année/mois.
3. Crée une archive ZIP à partir de ce dossier.
4. Conserve le fichier de suivi tant que le transfert n'a pas été validé.

L'archive est créée dans le dossier personnel de l'utilisateur :

```text
C:\Users\NomUtilisateur\medias_a_envoyer.zip
```

Si des médias ne peuvent pas être copiés, l'archive n'est pas considérée comme prête et le fichier de suivi est conservé.

#### Envoyer les médias sur l'iPhone

1. Ouvrir WeTransfer sur le PC.
2. Envoyer `medias_a_envoyer.zip`.
3. Récupérer le lien de téléchargement.
4. Ouvrir ce lien depuis l'iPhone.
5. Télécharger et extraire l'archive.
6. Récupérer les photos et vidéos dans la galerie du téléphone.

Cette étape nécessite une intervention manuelle.

#### Valider le transfert

Une fois les médias téléchargés et récupérés sur l'iPhone, relancer :

```bash
python suivi_telephone.py
```

Choisir l'option de validation et confirmer uniquement si le transfert est terminé.

Après confirmation, le programme :

- Vide `medias_a_envoyer.txt`.
- Supprime le dossier temporaire.
- Supprime l'archive ZIP.

**Attention :** la validation repose sur une confirmation manuelle. Le programme ne vérifie pas automatiquement que les médias sont bien présents dans la galerie de l'iPhone.

## Tester le programme

Avant de tester le programme avec ses propres photos, il est préférable d'utiliser le jeu de fichiers d'exemple présent dans `tests/`.

### 1. Préparer une destination de test

Dans `config.py`, remplacer temporairement la destination par défaut par :

```python
destination_par_defaut = Path.home() / "TransfertPhotos_test"
```

Cette destination sera créée à l'extérieur du dépôt.

### 2. Lancer le programme

Depuis la racine du projet :

```bash
python main.py
```

Lorsque le programme demande le chemin d'un dossier source, indiquer le chemin du dossier `tests/source_test`.

### 3. Vérifier le résultat

Vérifier les fichiers présents dans `TransfertPhotos_test` et le bilan affiché dans le terminal.

Le dossier `tests/destination_test` contient également des fichiers utiles pour préparer des essais de détection des doublons. Il n'est pas automatiquement utilisé comme destination.

Les essais avec `suivi_telephone.py` doivent également être réalisés avec une bibliothèque de test pour éviter de modifier le véritable fichier de suivi ou de créer une archive contenant des médias personnels.

Ces fichiers constituent un jeu de tests manuel et non une suite de tests automatisés.

## Fichiers ignorés par Git

Certains fichiers ne doivent pas être versionnés :

- `config_local.py` : chemins propres à l'ordinateur.
- `medias_a_envoyer.txt` : liste des chemins personnels à envoyer.
- `medias_a_envoyer.zip` : archive créée pour le transfert.
- `TransfertTelephoneTemp/` : dossier temporaire.
- Les photos et vidéos personnelles.
- Les environnements virtuels et fichiers temporaires Python.

Le fichier `.gitignore` permet d'exclure automatiquement ces éléments du dépôt.

## Limites actuelles

- L'accès aux fichiers d'un iPhone dépend de Windows, des autorisations accordées et de la disponibilité locale des médias.
- Les médias uniquement présents dans iCloud peuvent ne pas être accessibles via Windows Shell.
- Le transfert PC vers iPhone repose sur une archive ZIP et un téléchargement manuel via WeTransfer.
- La validation du transfert vers le téléphone n'est pas automatique.
- L'initialisation du suivi se base sur l'année et le mois des dossiers de la bibliothèque, sans distinction possible entre les jours d'un même mois.
- La détection des doublons et la récupération des dates dépendent des informations disponibles dans les fichiers et des méthodes utilisées par le programme.

Le projet reste en développement. L'objectif est d'améliorer progressivement la fiabilité des transferts, la gestion des doublons et la simplicité d'utilisation.
