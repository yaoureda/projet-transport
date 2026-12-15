from typing import NamedTuple, Self, cast
import os

from urllib.parse import quote
import requests
import polyline

LIEUX_PORT     = os.getenv("LIEUX_PORT")



class point(NamedTuple):
    lat: float
    lon: float

    def __str__(self):
        return f"{self.lon:.6f},{self.lat:.6f}"

    # la longueur de la liste labels est toujours 2 et contient le départ et l'arrivée
    @classmethod
    def from_labels(cls, labels: list[str]) -> list[Self]:
        resp = requests.post(
            f"http://lieux:{LIEUX_PORT}/graphql",
            json={
                "query": """
                    query ($start: String!, $end: String!) {
                        geocode_arr_dep(start: $start, end: $end) {
                            start { lat lon }
                            end { lat lon }
                        }
                    }
                """,
                "variables": {
                    "start": labels[0],
                    "end": labels[1]
                }
            }
        )

        resp.raise_for_status()
        trip = resp.json()["data"]["geocode_arr_dep"]

        return [
            cls(trip["start"]["lat"], trip["start"]["lon"]),
            cls(trip["end"]["lat"], trip["end"]["lon"])
        ]

    @classmethod
    def from_types(cls, types: list[str]):
        points = {}
        for type in types:
            resp = requests.post(
                f"http://lieux:{LIEUX_PORT}/graphql",
                json={ "query": f"{{ get_locations(type: {type}) {{ lat lon }}}}" }
            )
            resp.raise_for_status()
            points[type] = [cls(p["lat"], p["lon"]) for p in resp.json()["data"]["get_locations"]]
        return points



class osrm:
    profiles = {
        "car" : "http://osrm-car:5000" ,
        "foot": "http://osrm-foot:5000",
    }

    @staticmethod
    def call(service: str, profile: str, points: list[point], params = {}):
        # poly = polyline.encode(points) # ty: ignore[invalid-argument-type]
        # print(f"poly = {poly}")
        # serialized = ";".join(f"{p[0]},{p[1]}" for p in polyline.decode(poly))
        # print(serialized)
        serialized = ";".join(str(p) for p in points)
        resp = requests.get(f"{osrm.profiles[profile]}/{service}/v1/meow/{serialized}", params)

        resp.raise_for_status()
        if resp.json()["code"] != "Ok":
            raise Exception("osrm can't resolve the request : bad input")
        return resp.json()

    @staticmethod
    def route(profile: str, src: point, dst: point):
    # -> distance, time
        data = osrm.call("route", profile, [src, dst], { "overview": "false" })    
        return data["routes"][0]["distance"], data["routes"][0]["duration"]

    @staticmethod
    def matrix_axa(profile: str, a: list[point]):
    # -> mat[time]
        data = osrm.call("table", profile, a)
        return data["durations"]

    @staticmethod
    def matrix_axb(profile: str, a: list[point], b: list[point]):
        data = osrm.call("table", profile, a + b, {
            "sources":      ";".join(str(i)          for i in range(len(a))),
            "destinations": ";".join(str(len(a) + i) for i in range(len(b))),
        })
        return data["durations"]

    @staticmethod
    def gpx(profile: str, points: list[point]):
    # -> list[point]
        data = osrm.call("route", profile, points, { "overview": "full" })
        return polyline.decode(data["routes"][0]["geometry"])
