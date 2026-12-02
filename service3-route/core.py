from enum import Enum

import folium
import geopy.distance
import polyline
import requests

import sample
from sample import point



### API calls

def serialize_points(points: list[point]):
    return ";".join(f"{lon:.6f},{lat:.6f}" for lat, lon in points)

class Profile():
    def __init__(self, port: int):
        self.endpoint = f"http://127.0.0.1:{port}"

    def call(self, service: str, points: list[point], params = {}):
        resp = requests.get(f"{self.endpoint}/{service}/v1/meow/{serialize_points(points)}", params)

        if resp.status_code == 200 and resp.json()["code"] == "Ok":
            return resp.json()
        return None

    def shortest(self, src: point, dst: point):
    # -> distance, time
        data = self.call("route", [src, dst], { "overview": "false" })    
        return data["routes"][0]["distance"], data["routes"][0]["duration"]

    def matrix(self, points: list[point]):
    # -> mat[time]
        data = self.call("table", points)
        return data["durations"]
    
    def gpx(self, points: list[point]):
    # -> list[point]
        data = self.call("route", points, { "overview": "full" })
        # print(data["routes"][0]["duration"])
        return polyline.decode(data["routes"][0]["geometry"])

    def path(self, src: point, dst: point, landmarks: list[point], p: float):
    # -> list[point]
        dist, time = self.shortest(src, dst)
        max_dist = (1 + p/100) * dist
        max_time = (1 + p/100) * time
        # print(f"max_dist = {max_dist}\nmax_time = {max_time}")
    
        landmarks = prune(src, dst, landmarks, max_dist)
        d_mat = self.matrix(landmarks + [src, dst])
        d = lambda i, j: d_mat[i][j]
        # print(d_mat)

        indices, _ = greedy(len(landmarks), d, max_time)
        return [src] + [landmarks[i] for i in indices[1:-1]] + [dst]



### result format

x_icon      = folium.Icon(prefix="fa", icon="circle-xmark", color="red"  )
prints_icon = folium.Icon(prefix="fa", icon="circle"      , color="green")

def render(path: list[point], landmarks: list[point] = [], gpx: list[point] | None = None):
    m = folium.Map(tiles="OpenTopoMap")

    if gpx is None:
        gpx = path
    folium.PolyLine(gpx, weight=6, color="green").add_to(m)

    for i, p in enumerate(path):
        folium.Marker(p, tooltip=str(i), icon=prints_icon).add_to(m)

    for l in landmarks:
        if l not in path:
            folium.Marker(l, icon=x_icon).add_to(m)
    m.fit_bounds(path + landmarks)

    return m



### logic

def min_dist(a: point, b: point):
    return geopy.distance.geodesic(a, b).meters

def prune(src: point, dst: point, landmarks: list[point], max_dist):
    f = lambda p: min_dist(src, p) + min_dist(p, dst) <= max_dist
    return list(filter(f, landmarks))

# for n landmarks, src and dst have indices n and n+1 in d
def greedy(n, d, max, score = lambda _: 1):
    path = [n, n+1]
    path_d = d(n, n+1)
    visited = [False for _ in range(n)]

    while True:
        best = None
        best_w = 0

        for l in range(n):
            if not visited[l]:
                for i in range(1, len(path)):
                    extra = d(path[i-1], l) + d(l, path[i]) - d(path[i-1], path[i])
                    # print(extra, path[i-1], l, path[i])

                    if path_d + extra <= max:
                        w = score(l) / (1 + extra)
                        if w > best_w:
                            best = (i, l)
                            best_w = w
        if best == None:
            return path, path_d

        i, l = best
        path.insert(i, l)
        path_d += extra
        visited[l] = True
