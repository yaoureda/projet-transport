from enum import Enum
import os, math
import folium
import polyline

from wrapper import point, osrm



### ahhh, logic

def path(profile: str, src: point, dst: point, landmarks: dict[str, list[point]], p: float)\
    -> list[point]:
    dist, time = osrm.route(profile, src, dst)
    max_dist = (1 + p/100) * dist
    max_time = (1 + p/100) * time
    # print(f"max_dist = {max_dist}\nmax_time = {max_time}")

    landmarks_points = [p for type in landmarks for p in landmarks[type]]
    landmarks_points = prune_rough(src, dst, landmarks_points, max_dist)
    landmarks_points = prune_fine(profile, src, dst, landmarks_points, max_time)

    d_mat = osrm.matrix_axa(profile, landmarks_points + [src, dst])
    d = lambda i, j: d_mat[i][j]

    indices, _ = greedy(len(landmarks_points), d, max_time)
    return [src] + [landmarks_points[i] for i in indices[1:-1]] + [dst]

def haversine(a: point, b: point) -> float:
    a_lat, a_lon = math.radians(a.lat), math.radians(a.lon)
    b_lat, b_lon = math.radians(b.lat), math.radians(b.lon)
    dlat = b_lat - a_lat
    dlon = b_lon - a_lon
    h = math.sin(dlat / 2) ** 2 + math.cos(a_lat) * math.cos(b_lat) * math.sin(dlon / 2) ** 2
    return 2 * 6_371_000 * math.asin(math.sqrt(h))

def prune_rough(src: point, dst: point, landmarks: list[point], max_dist: float) -> list[point]:
    f = lambda p: haversine(src, p) + haversine(p, dst) <= max_dist
    return list(filter(f, landmarks))

def prune_fine(profile: str, src: point, dst: point, landmarks: list[point], max_time: float):
    d = osrm.matrix_axb(profile, [src, dst], landmarks)
    f = lambda item: d[0][item[0]] + d[1][item[0]] <= max_time
    return [l for _, l in filter(f, enumerate(landmarks))]

def greedy(n: int, d, max: float, score = lambda _: 1)\
    -> tuple[list[int], float]:
    path   =  [n, n+1] # n, n+1 are the indices of src, dst in d
    path_d = d(n, n+1)
    visited = [False for _ in range(n)]

    while True:
        best = None
        best_extra, best_w = 0, 0

        for l in range(n):
            if not visited[l]:
                for i in range(1, len(path)):
                    extra = d(path[i-1], l) + d(l, path[i]) - d(path[i-1], path[i])

                    if path_d + extra <= max:
                        w = score(l) / (1 + extra)
                        if w > best_w:
                            best = (i, l)
                            best_extra, best_w = extra, w
        if best == None:
            return path, path_d

        i, l = best
        path.insert(i, l)
        path_d += best_extra
        visited[l] = True



### result format

icon_config = {
    "TOILET": { "icon": "restroom", "color": "purple" },
    "PARK"  : { "icon": "tree"    , "color": "green"  },
}

def render(path: list[point], landmarks: dict[str, list[point]], gpx: list[point]):
    m = folium.Map(tiles="OpenTopoMap")

    folium.PolyLine(gpx, weight=5, color="red").add_to(m)
    folium.Marker(path[0] , tooltip="start", icon=folium.Icon(color="red")).add_to(m)
    folium.Marker(path[-1], tooltip="end"  , icon=folium.Icon(color="red")).add_to(m)

    for type in landmarks:
        for l in landmarks[type]:
            color = "red" if l in path else icon_config[type]["color"] 
            folium.Marker(l, icon=folium.Icon(prefix="fa", icon=icon_config[type]["icon"], color=color)).add_to(m)
    
    m.fit_bounds(path)
    return m.get_root().render()
