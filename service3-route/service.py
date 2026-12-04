from flask import Flask, request, make_response
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity
import json, os

from core import Profile, render
import sample



PORT   = int(os.getenv("ROUTE_PORT", 5000))
SECRET = os.getenv("JWT_SECRET")

app = Flask("route")

app.config["JWT_SECRET_KEY"] = SECRET
app.config["JWT_TOKEN_LOCATION"]= ["headers","cookies"]
app.config["JWT_COOKIE_SECURE"] = False

jwt = JWTManager(app)

profiles = {
    "car" : Profile("http://osrm-car:5000"),
    "foot": Profile("http://osrm-foot:5000")
}



def in_or(key, d, fallback):
    if key in d:
        return d[key]
    return fallback

@app.route("/route", methods=["GET"])
def route_get():
    src = in_or("src", request.args, sample.src)
    dst = in_or("dst", request.args, sample.dst)
    landmarks = sample.landmarks
    profile = profiles[in_or("profile", request.args, "car")]
    p = int(in_or("p", request.args, 20))

    path = profile.path(src, dst, landmarks, p)
    gpx = profile.gpx(path)
    
    return render(path, landmarks, gpx).get_root().render()

@app.route("/route", methods=["POST"])
def route_post():
    src = in_or("src", request.json, sample.src)
    dst = in_or("dst", request.json, sample.dst)
    landmarks = sample.landmarks
    profile = profiles[in_or("profile", request.json, "car")]
    p = int(in_or("p", request.json, 20))
    
    return profile.gpx(profile.path(src, dst, landmarks, p))



if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT)
