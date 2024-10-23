from flask_pymongo import PyMongo
from . import db
from werkzeug.security import generate_password_hash

class User:
    def __init__(self,username,bits_id,password):
        self.username = username
        self.bits_id = bits_id
        self.password = generate_password_hash(password)

    def save_to_database(self):
        db.user.insert_one({
            "username" : self.username,
            "bits_id": self.bits_id,
            "password" : self.password
        })
    
    def find_by_username(username):
        return db.user.find_one({"username": username})
    
    def find_by_bits_id(bits_id):
        return db.user.find_one({"bits_id" : bits_id})
    
    def find_by_password(password):
        hashpass = generate_password_hash(password)
        return db.user.find_one({"password" : hashpass})
    