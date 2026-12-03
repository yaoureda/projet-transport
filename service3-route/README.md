# service 3 : route

## requêtes

* GET | POST `/route` :
  * `src` : point de départ
  * `dst` : point d'arrivée
  * `landmarks` : points d'intérêt
  * `profile` : mode de déplacement (`car` ou `foot`)
  * `p` : détour autorisé en %

  ### GET
  réponse : preview du chemin \
  exemple : `/route?profile=foot&p=0`

  ### POST
  réponse : gpx du chemin \
  exemple body :
  ```json
  {
    "profile": "foot",
    "p": 0
  }
  ```



## setup

télécharger la region OpenStreetMap au format **.osm.pbf** dans `service3-route/pbf/nom_du_fichier.osm.pbf` (voir [Geofabrik](https://download.geofabrik.de/))

mettre la variable d'environnement **PBF=nom_du_fichier**



## demo

télécharger la région OpenStreetMap : \
`wget -o service3-route/pbf/paca.osm.pbf https://download.geofabrik.de/europe/france/provence-alpes-cote-d-azur/provence-alpes-cote-d-azur-latest.osm.pbf`

lancer cette partie du projet uniquement : \
`PBF=paca docker compose --profile service3 up`
