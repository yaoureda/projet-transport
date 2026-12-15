from dns.dnssec import dnskey_rdataset_to_cdnskey_rdataset
import json, hashlib, base64
import os
import time
import requests
from concurrent import futures
from pymongo import MongoClient
from bson.json_util import dumps
from werkzeug.exceptions import NotFound
from flask import Flask, render_template, request, jsonify, make_response
from flask_jwt_extended import (
   JWTManager,
   create_access_token,
   get_jwt_identity,
   jwt_required,
   set_access_cookies,
   get_jwt
)



PORT   = int(os.getenv("USER_PORT", 5000))
SECRET = os.getenv("JWT_SECRET")

app = Flask(__name__)

app.config["JWT_SECRET_KEY"] = SECRET
app.config["JWT_TOKEN_LOCATION"]= ["headers","cookies"]
app.config["JWT_COOKIE_SECURE"] = False

jwt = JWTManager(app)

client = MongoClient(os.getenv("MONGO_URI"))

db = client["users"]
collection = db["users"]

def hexhash(text):
   return hashlib.sha256(text.encode("utf-8")).hexdigest()



@app.route("/signup", methods=["POST"])
def signup():
   body = request.get_json()
   id       = body["id"]
   password = body["password"]
   name = body["name"]


   if collection.find_one({ "id": id }):
      return jsonify({ "Error": "id taken" }), 403

   collection.insert_one({
      "id": id,
      "password": hexhash(password),
      "name" : name,
      "admin": body.get("admin", False)
   })
   
   return jsonify({ "success": "signed up" }), 200


# Authentication route
@app.route("/login", methods= ["POST"])
def login():

   name = request.args.get("name")
   password = request.args.get("password")

   query = {"name": str(name), "password": hexhash(password)}
   user = collection.find_one(query)

   if user :
      additional_claims = {"admin": user.get("admin", False)}
      token = create_access_token(identity = user["id"], additional_claims = additional_claims)
      
      last_active = int(time.time())
      user["last_active"] = last_active
      collection.replace_one(query , user)
      response = make_response(jsonify(token), 200)
      set_access_cookies(response, token)
      return response
   return make_response(jsonify({"Error":"User not in database"}), 400)


# Get user infos 
@app.route("/user/<userid>", methods= ['GET'])
@jwt_required()
def infos(userid):

   claims = get_jwt()
   is_admin = claims.get("admin", False)

   if get_jwt_identity() != userid and not is_admin:
      return make_response(jsonify({"Error": "Access denied"}), 403)

   query = {"id": str(userid)}
   user = collection.find_one(query)

   if user :
      return make_response(dumps(user), 200)

   return make_response(jsonify({"Error":"User in not in database"}), 404)

# Put preferences in db
@app.route("/user/<userid>", methods= ['PUT'])
@jwt_required()
def add_preferences(userid):
   if get_jwt_identity() != userid:
        return jsonify({"Error": "Access denied"}), 403

   req = request.get_json()
   query = {"id": str(userid)}

   collection.update_one(query, {"$set":{"preferences": req}})
   user = collection.find_one(query)

   return make_response(dumps(user), 200)

# get preferences
@app.route("/preferences", methods=["GET"])
@jwt_required()
def get_preferences():
    userid = get_jwt_identity()
    user = collection.find_one({"id": userid})

    if user is None:
        return jsonify({"Error": "User not found"}), 404

    return jsonify(user.get("preferences", {})), 200
   


if __name__ == "__main__":
   app.run(host='0.0.0.0', port=PORT)
