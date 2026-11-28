from flask import Flask, request, make_response
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity
# import gpxpy
import folium
import compute

app = Flask("2")
jwt = JWTManager(app)

# @app.route("/route", methods=["POST"])
# def route():
#     src = request.json["src"]
#     dst = request.json["dst"]
#     landmarks = compute.sample if "default" in request.arg else request.json["landmarks"] 

#     return 200, compute.path(src, dst, landmarks, 20)

def in_or(key, d, fallback):
    if key in d:
        return d[key]
    return fallback

@app.route("/route", methods=["GET"])
def route():
    src = in_or("src", request.args, compute.sample.src)
    dst = in_or("dst", request.args, compute.sample.dst)
    landmarks = compute.sample.L
    p = int(in_or("p", request.args, 20))
    path = compute.path(src, dst, landmarks, p)
    
    return compute.render_map(path, landmarks).get_root().render()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
