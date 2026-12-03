# GÉOCODAGE VIA LE MICROSERVICE GEOCODING


# Imports
import requests
import os


# Variables globales
GEOCODE_URL = os.getenv(
    "GEOCODE_URL",
    "http://geocoding:3005/geocode"
)

TIMEOUT = 25


# Fonction de géocodage
def geocode(req):

    response = requests.get(
        GEOCODE_URL,
        params={"label": req},
        timeout=TIMEOUT
    )

    response.raise_for_status()

    return response.json()


# Fonction géocodage départ arrivée
def geocode_arr_dep(start, end):
    return {"start": geocode(start), "end": geocode(end)}


# Test local
if __name__ == "__main__":
    print(geocode("gare de nantes"))
    print(geocode("abcd"))
    print(geocode_arr_dep("gare de nantes", "imt atlantique"))  