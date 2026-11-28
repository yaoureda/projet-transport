from types import SimpleNamespace
import requests
from geopy.distance import geodesic
import folium
import webbrowser, os

point = tuple[float, float] # (lat, lon)

sample = SimpleNamespace(
    src = (43.132409563657134, 5.97027218173274),
    dst = (43.13847452887132, 5.999126864548876),
    L = [
        (43.10275804266359, 5.926013122448396),   # tour royale
        (43.118139548694344, 5.936227790018351),  # mayol
        (43.125940379725904, 5.9301727756148255), # liberte
        (43.14997115200894, 5.9292903547429505),  # musee faron
        (43.137011542081524, 6.017148037558291),  # universite
        (43.126953456671984, 5.977133367561477),  # rouviere
        (43.10991133072506, 5.976610402251378),   # mejean
        (43.10809716000813, 5.946720803810651),   # mourillon
        (43.1192251380747, 6.012281608912714),    # parc du plan
        (43.13649035642034, 6.00672212266688),    # avenue 83
        (43.13818512661311, 5.987695684760487)    # char verdun
    ]
)

# OSRM demo server is car only !!!!
api = "http://router.project-osrm.org"

def format_points(points):
    return ";".join(f"{lon:.6f},{lat:.6f}" for (lat, lon) in points)

def get(service: str, points: list[point], params = {}):
    resp = requests.get(f"{api}/{service}/v1/driving/{format_points(points)}", params)

    if resp.status_code == 200 and resp.json()["code"] == "Ok":
        return resp.json()
    return None

def route(src: point, dst: point):
    data = get("route", [src, dst], {"overview": "false"})    
    return data["routes"][0]["distance"], data["routes"][0]["duration"]
 
def table(points: list[point]):
    data = get("table", points)
    return data["durations"]

def min_dist(a: point, b: point):
    return geodesic(a, b).meters

def prune(src: point, dst: point, L: list[point], max_dist):
    f = lambda p: min_dist(src, p) + min_dist(p, dst) <= max_dist
    return list(filter(f, L))

    # print(f"short = {dist(src, dest)}, max = {max}")
    # r = []
    # for p in points:
    #     d = dist(src, p) + dist(p, dest)
    #     print(d)
    #     if d <= max:
    #         r.append(p)
    # print(len(r))
    # return r

# src and dst have indices n-2 and n-1 in d
def greedy(n, d, max, score = lambda _: 1):
    path = [n, n+1]
    path_d = d(n, n+1)
    visited = [False for i in range(n)]

    while True:
        best = None
        best_w = 0

        for p in range(n):
            if not visited[p]:
                for i in range(1, len(path)):
                    extra = d(path[i-1], p) + d(p, path[i]) - d(path[i-1], path[i])
                    # print(extra, path[i-1], p, path[i])

                    if path_d + extra <= max:
                        w = score(p) / extra
                        if w > best_w:
                            best = (i, p)
                            best_w = w
        if best == None:
            return path, path_d

        i, p = best
        path.insert(i, p)
        path_d += extra
        visited[p] = True

def path(src: point, dst: point, L: list[point], p: float):
    dist, time = route(src, dst)
    max_dist = (1 + p/100) * dist
    max_time = (1 + p/100) * time
    # print(f"max_dist = {max_dist}\nmax_time = {max_time}")
    
    L = prune(src, dst, L, max_dist)
    d_mat = table(L + [src, dst])
    d = lambda i, j: d_mat[i][j]
    # print(d_mat)

    indices, _ = greedy(len(L), d, max_time)
    return [src] + [L[i] for i in indices[1:-1]] + [dst]

def render_map(path: list[point], L: list[point]):
    m = folium.Map(location=path[0], zoom_start=10, tiles="OpenTopoMap")
    folium.PolyLine(path, color="green").add_to(m)
    folium.Marker(path[0],  icon=folium.Icon(color="green"), tooltip="start").add_to(m)
    folium.Marker(path[-1], icon=folium.Icon(color="green"), tooltip="end").add_to(m)
    for l in L:
        folium.Marker(l, icon=folium.Icon(color="red")).add_to(m)
    m.fit_bounds(path + L)

    return m



if __name__ == "__main__":
    src = sample.src
    dst = sample.dst
    landmarks = sample.L
    path = path(src, dst, landmarks, 20)

    m = render_map(path, landmarks)
    m.save("map.html")
    webbrowser.open("file://" + os.path.abspath("map.html"))
