from flask import Flask, request, make_response, redirect
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity
import requests
import json, os

from wrapper import point
import core

    

PORT   = int(os.getenv("ROUTE_PORT", 5002))

USER_PORT = int(os.getenv("USER_PORT", 5000))
SECRET = os.getenv("JWT_SECRET")

app = Flask("route")

app.config["JWT_SECRET_KEY"] = SECRET
app.config["JWT_TOKEN_LOCATION"]= ["headers","cookies"]
app.config["JWT_COOKIE_SECURE"] = False

jwt = JWTManager(app)



@app.route("/route", methods=["GET"])
def route():
    src_label = request.args.get("src", "imt atlantique nantes")
    dst_label = request.args.get("dst", "gare de nantes")
    src, dst = point.from_labels([src_label, dst_label])
    
    types = request.args.get("types", "TOILET").upper().split(",")
    landmarks = point.from_types(types)

    profile = request.args.get("profile", "car")
    p = int(request.args.get("p", 20))

    path = core.path(profile, src, dst, landmarks, p)
    gpx = core.osrm.gpx(profile, path)
    
    return core.render(path, landmarks, gpx)

@app.route("/route/personalized", methods=["GET"])
@jwt_required()
def route_personalized():
    preferences = get_preferences()

    src_label = request.args.get("src", "imt atlantique nantes")
    dst_label = request.args.get("dst", "gare de nantes")
    src, dst = point.from_labels([src_label, dst_label])

    types = request.args.get("types", "TOILET").upper().split(",")
    landmarks = point.from_types(types)

    profile = preferences.get("profile", "car")
    p = int(preferences.get("p", 20))

    if profile not in ["car", "foot"]:
        return {"error": "Invalid profile"}, 400

    if p < 0:
        return {"error": "Invalid percentage"}, 400

    path = core.path(profile, src, dst, landmarks, p)
    gpx = core.osrm.gpx(profile, path)

    return core.render(path, landmarks, gpx)

@app.route("/route", methods=["POST"])
def route_post():
    ...

def get_preferences():
    resp = requests.get(
        f"http://user:{USER_PORT}/preferences",
        headers={
            "Authorization": request.headers.get("Authorization", "")
        },
        cookies=request.cookies,
        timeout=10
    )

    resp.raise_for_status()
    return resp.json()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT)
