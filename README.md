# Projet Transport

## Auteurs

Adrien BUECHER
Ossama EL HADARY
Nicolas TRAVERT
Reda YAOU

## Présentation

Ce projet permet de calculer des itinéraires personnalisés à pied ou
en voiture, en passant par des points d'intérêt (parcs et toilettes
publiques), tout en respectant un pourcentage de détour autorisé.

L'utilisateur peut également créer un compte et enregistrer ses
préférences de déplacement. Il s'agit du profile (foot ou car) et le détour 
autorisé (int)

Exemple de préférence utilisateur:
```json
{
    "profile": "foot",
    "p": 30
}
```

## Fonctionnement principal

Le service 3 fait appel au service 2 pour récupérer les coordonnées des points d'intérêt (parcs et toilettes publiques), au service 4 pour obtenir les coordonnées du départ et de l'arrivée, et au service 1 pour récupérer les préférences de l'utilisateur (mode de déplacement et pourcentage de détour autorisé).

Il exploite ensuite OSRM et un algorithme glouton pour calculer un itinéraire adapté à ces préférences, puis retourne une carte interactive via l'endpoint /route/personalized.

## Tests Insomia

Des tests Insomia pour tous les services sont disponibles sur la racine du projet.

Un fichier GET_TESTS.md présent sur le dossier /service3-route permet de tester les 
GET du service 3 qui ne demandent pas d'authentification préalable. Ils permettent de 
visualiser la carte avec les lieux d'intérêt.

## Architecture

Le projet repose sur quatre microservices :

| Service | Langage | Type d'API | Fonctionnalités | Port |
| --- | --- | --- | --- | --- |
| User | Python | REST | Gestion des utilisateurs, authentification JWT et préférences | 5000 |
| Lieux | Python | GraphQL | Récupération et recherche des points d'intérêt | 3002 |
| Route | Python | REST | Calcul et visualisation des itinéraires avec OSRM | 5002 |
| Geocoding | JavaScript | REST | Conversion des noms de lieux en coordonnées GPS | 3005 |

Les données sont stockées dans MongoDB.

## Installation et lancement

**Attention :** Le lancement du projet nécessite le téléchargement d'un
fichier OpenStreetMap contenant les données géographiques de la
région Pays de la Loire.

En raison de sa taille importante, ce fichier n'est pas inclus dans le
dépôt GitHub et a été ajouté au `.gitignore`.

Le téléchargement du fichier et la première initialisation des
conteneurs Docker peuvent prendre une vingtaine de minutes, selon
les performances de la machine et la connexion Internet.

Les données générées sont ensuite conservées dans un volume Docker,
ce qui permet d'accélérer les lancements suivants.

### Téléchargement des données OpenStreetMap

Depuis la racine du projet :

```bash
mkdir -p service3-route/pbf

curl -fL https://download.geofabrik.de/europe/france/pays-de-la-loire-latest.osm.pbf \
-o service3-route/pbf/pays-de-la-loire.osm.pbf
```

### Lancement

```bash
docker compose up --build -d
```

Vérifier l'état des conteneurs :

```bash
docker compose ps -a
```

### Arrêt de l'application

```bash
docker compose down
```