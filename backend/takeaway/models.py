from flask_pymongo import PyMongo
from . import db, bcrypt, login_manager
from werkzeug.security import generate_password_hash, check_password_hash
from bson import ObjectId 
from flask_login import UserMixin

@login_manager.user_loader
def load_user(user_id):
    if ObjectId.is_valid(user_id):
        user_data = db.user.find_one({"_id": ObjectId(user_id)})
        if user_data:
            return User(name = user_data['name'],
                    phone_number=user_data['phone_number'],
                    bits_id=user_data['bits_id'],
                    username=user_data['username'],
                    password_hash=user_data['password'],
                    user_id = str(user_data['_id']))
    return None


class User(UserMixin):
    def __init__(self,name,phone_number,bits_id,username,password=None,password_hash=None,user_id=None):
        self.name = name
        self.phone_number = phone_number
        self.bits_id = bits_id
        self.username = username
        self.password_hash = password_hash or bcrypt.generate_password_hash(password) 
        self.user_id = user_id

    def get_id(self):
        return str(self.user_id)

    @property
    def password(self):
        raise AttributeError('Password is not readable')
    
    #@password.setter
    #def password(self, plain_text_password):
        #self.password_hash = bcrypt.generate_password_hash(plain_text_password).decode('utf-8')

    def check_password_correction(self,attempted_password):
        return bcrypt.check_password_hash(self.password_hash, attempted_password)
        
    def save_to_database(self):
        result = db.user.insert_one({
            "name" : self.name,
            "phone_number" : self.phone_number,
            "bits_id": self.bits_id,
            "username" : self.username,
            "password" : self.password_hash
        })
        self.user_id = str(result.inserted_id) 
    
    def reset_password(self,username,new_plain_text_password):
        self.password_hash = bcrypt.generate_password_hash(new_plain_text_password)
        db.user.update_one(
            {"username" : username},
            {"$set":{"password" : self.password_hash}}
        )

    @staticmethod
    def find_by_name(name):
        user_data = db.user.find_one({"name": name})
        if user_data:
            return User(name=user_data['name'], phone_number=user_data['phone_number'], bits_id = user_data['bits_id'], username = user_data['username'], password_hash=user_data['password'], user_id = str(user_data['_id']))
        else:
            return None
    
    @staticmethod
    def find_by_phone_number(phone_number):
        user_data = db.user.find_one({"phone_number" : phone_number})
        if user_data:
            return User(name=user_data['name'], phone_number=user_data['phone_number'], bits_id = user_data['bits_id'], username = user_data['username'], password_hash=user_data['password'], user_id = str(user_data['_id']))
        else:
            return None
    
    @staticmethod
    def find_by_bits_id(bits_id):
        user_data = db.user.find_one({"bits_id" : bits_id})
        if user_data:
            return User(name=user_data['name'], phone_number=user_data['phone_number'], bits_id = user_data['bits_id'], username = user_data['username'], password_hash=user_data['password'], user_id = str(user_data['_id']))
        else:
            return None
    
    @staticmethod
    def find_by_username(username):
        user_data = db.user.find_one({"username" : username})
        if user_data:
            return User(name=user_data['name'], phone_number=user_data['phone_number'], bits_id = user_data['bits_id'], username = user_data['username'], password_hash=user_data['password'], user_id = str(user_data['_id']))
        else:
            return None
    
    