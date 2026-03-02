from pymongo import MongoClient
import os
from bson import ObjectId
import bcrypt
import certifi

def init_db():
    uri = os.environ.get('MONGO_URI')
    client = MongoClient(
        uri,
        tlsCAFile=certifi.where(),
        serverSelectionTimeoutMS=5000
    )
    return client['FlaskApp-Docker']

def get_items(db):
    return [ {"_id": str(doc['_id']), "name": doc['name']} for doc in db.items.find() ]

def add_item(db, data):
    result = db.items.insert_one({"name": data['name']}) 
    return {"inserted_id": str(result.inserted_id)}

def delete_item(db, item_id):
    db.items.delete_one({'_id': ObjectId(item_id)}) 
    return {"status": "deleted"}

def register_user(db, data):
    # Check if user already exists
    if db.users.find_one({"username": data["username"]}):
        return {"error": "Username already exists"}

    # Hash password
    hashed_password = bcrypt.hashpw(
        data["password"].encode("utf-8"),
        bcrypt.gensalt()
    )

    user = {
        "username": data["username"],
        "password": hashed_password
    }

    result = db.users.insert_one(user)
    return {"message": "User registered successfully", "user_id": str(result.inserted_id)}


def authenticate_user(db, data):
    user = db.users.find_one({"username": data["username"]})

    if not user:
        return {"error": "Invalid username or password"}

    # Check password
    if bcrypt.checkpw(data["password"].encode("utf-8"), user["password"]):
        return {"message": "Login successful", "username": user["username"]}

    return {"error": "Invalid username or password"}