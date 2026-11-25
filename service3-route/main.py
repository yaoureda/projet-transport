import requests
from geopy.distance import geodesic

point = tuple[float, float]

# OSRM demo server is car only !!!!
API = "http://router.project-osrm.org"

def format_points(points):
    return ";".join(f"{lon:.6f},{lat:.6f}" for (lat, lon) in points)

def get(service, points, params = {}):
    resp = requests.get(f"{API}/{service}/v1/driving/{format_points(points)}", params)

    if resp.status_code == 200 and resp.json()["code"] == "Ok":
        return resp.json()

# distance in m
def shortest(a, b):
    data = get("route", [a, b], {"overview": "false"})    
    return data["routes"][0]["duration"], data["routes"][0]["distance"]

# matrix of durations in sec
def matrix(points):
    data = get("table", points)
    return data["durations"]

def dist(a, b):
    return 1_000 * geodesic(a, b).kilometers

def prune(src, dest, points, max):
    # return list(filter(lambda p: dist(src, p) + dist(p, dest) <= max, points))
    print(f"short = {dist(src, dest)}, max = {max}")
    r = []
    for p in points:
        d = dist(src, p) + dist(p, dest)
        print(d)
        if d <= max:
            r.append(p)
    print(len(r))
    return r

def greedy(n, d, max):
    path = [0, 1]
    length = d[0][1]
    print(f"length = {length}")
    visited = [i < 2 for i in range(n)]

    while True:
        best = None
        best_score = 0
        for p in range(n):
            if not visited[p]:
                for i in range(1, len(path)):
                    extra = d[path[i-1]][p] + d[p][path[i]] - d[path[i-1]][path[i]]
                    print(p, extra)
                    if length + extra <= max:
                        score = 1 / extra # todo: score function for different landmarks
                        if score > best_score:
                            best = (i, p)
                            best_score = score
        if best == None:
            print(f"length = {length}")
            return path

        visited[best[1]] = True
        path.insert(best[0], best[1])
        length += extra

def full(src, dest, landmarks, p):
    time, dist = shortest(src, dest)
    max_time = (1 + p) * time
    max_dist = (1 + p) * dist
    print(f"max_time = {max_time}, max_dist = {max_dist}")
    
    landmarks = prune(src, dest, landmarks, max_dist)
    d = matrix([src, dest] + landmarks)

    return greedy(2 + len(landmarks), d, max_time)



src = (43.1281, 5.9300)  # train station
dest = (43.12711006342671, 5.97720846941556) # Rouviere

landmarks = [
    (43.124500264248425, 5.97462812145713), # Sainte-Musse
    (43.1252, 5.9296),  # Place de la Liberté
    (43.1217, 5.9318),  # opera
    (43.1235, 5.9335),  # Cours Lafayette market
    (43.1180, 5.9320),  # Vieille Darse
    (43.1177, 5.9296),  # Musée de la Marine
    (43.1185, 5.9255),  # Place d'Armes
    (43.1085, 5.9470),  # Mourillon beach
    (43.1322, 5.9375),  # Mont Faron cable car base
    (43.1130, 5.9170),  # Port Marchand
    (43.1370, 5.9250),  # Pont du Las
    (43.1235, 5.9290),  # Place Victor Hugo
    (43.0990, 5.9770),  # Cap Brun
    (43.0980, 5.9430),  # Tour Royale
    (43.1310, 5.9260),  # Siblas
    (43.1330, 5.9150),  # Les Routes
    (43.1320, 5.9570),  # Saint-Jean du Var
    (43.1200, 5.9200),  # Serinette
    (43.1255, 5.9395),  # Mayol area
]

if __name__ == "__main__":
    # print(format_points([a, b, c]))
    # print(single(a, b))
    # print(matrix([a, b, c]))

    print(full(src, dest, landmarks, 1))
