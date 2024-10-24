from flask_pymongo import PyMongo
from . import db
from werkzeug.security import generate_password_hash

class User:
    def __init__(self,name,phone_number,bits_id,username,password):
        self.name = name
        self.phone_number = phone_number
        self.bits_id = bits_id
        self.username = username
        self.password = generate_password_hash(password)

    def save_to_database(self):
        db.user.insert_one({
            "name" : self.name,
            "phone_number" : self.phone_number,
            "bits_id": self.bits_id,
            "username" : self.username,
            "password" : self.password
        })
    
    def find_by_username(username):
        return db.user.find_one({"username": username})
    
    def find_by_bits_id(bits_id):
        return db.user.find_one({"bits_id" : bits_id})
    
    def find_by_password(password):
        hashpass = generate_password_hash(password)
        return db.user.find_one({"password" : hashpass})
    