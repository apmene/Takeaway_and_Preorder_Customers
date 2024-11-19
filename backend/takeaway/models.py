from flask import flash
from flask_pymongo import PyMongo
from . import db, bcrypt, login_manager
from werkzeug.security import generate_password_hash, check_password_hash
from bson import ObjectId 
from flask_login import UserMixin, current_user
from wtforms import ValidationError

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
        self.order_history = []

    def get_id(self):
        return str(self.user_id)

    @property
    def password(self):
        raise AttributeError('Password is not readable')
    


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
    
class Item():
    def __init__(self,name=None,eatery=None,item_id=None,description=None,unit_price=None):
        self.name = name
        self.eatery = eatery
        self.item_id = item_id
        self.description = description
        self.unit_price = unit_price
    
    #for deletion from the cart to work
    def __hash__(self):
        # Define a hash based on unique attributes (e.g., item_id)
        return hash(self.item_id)

    def __eq__(self, other):
        # Equality check for item comparison
        return isinstance(other, Item) and self.item_id == other.item_id
    
    def total_price(self,quantity):
        return self.unit_price*quantity

    @staticmethod
    def find_by_item_id(item_id):
        item_data = db.item.find_one({"item_id": item_id})
        if item_data:
            return Item(name=item_data['name'],eatery = item_data['eatery'],item_id = item_data['item_id'],description = item_data['description'], unit_price=item_data['unit_price'])
        else:
            return None        

    @staticmethod
    def find_by_eatery_name(eatery_name):
        return list(db.item.find({"eatery" : eatery_name}))

class Cart():
    def __init__(self):
        self.items = {};
        self.grand_total = 0
        self.mode_of_payment = None

    def add_item(self,item_data,quantity=1):
        if item_data:
            item = Item(name = str(item_data.item_name.data._value()),
                        eatery=str(item_data.item_eatery.data._value()),
                        item_id=str(item_data.item_id.data._value()),
                        description=str(item_data.item_description.data), 
                        unit_price=float(item_data.item_price.data._value()))
            if item not in self.items:
                self.items[item] = quantity
                flash("Item added to cart!", category="success")
            else :
                flash('Item is already in the cart!', category="success")
        self.calculate_total_price()

    def remove_item(self,item):
        print(f'deleting {item.name}')
        del self.items[item]
        self.calculate_total_price()

    def clear_cart(self):
        self.items.clear()
        self.calculate_total_price()
    
    def increment(self,item):
        self.items[item]+=1
        self.calculate_total_price()

    def decrement(self,item):
        if self.items[item] == 1:
            self.remove_item(item = item)
            flash('Item removed from cart!', category='success')
        else : 
            self.items[item] -= 1
        self.calculate_total_price()

    def calculate_total_price(self):
        self.grand_total = sum(item.total_price(quantity=quantity) for item, quantity in self.items.items())
        return self.grand_total

    def show_cart(self):
        for item, quantity in self.items.items(): 
            print(f'Item : {item.name}, Quantity : {quantity}, Price : {item.unit_price}, Total Price : {item.total_price(quantity = quantity)}')
        print(f'Grand Total : {self.total_price()}')

    def to_dict(self):
        print(f"Items in cart: {self.items}")
        return {
            'items': {item.item_id: {'quantity': quantity, 'item': {
                'name': item.name,
                'eatery': item.eatery,
                'item_id': item.item_id,
                'description': item.description,
                'unit_price': item.unit_price
            }} for item, quantity in self.items.items()}
        }

    @classmethod
    def from_dict(cls, data):
        cart = cls()
        for item_id, item_data in data['items'].items():
            item = Item(**item_data['item'])  # Unpack the dictionary to create an Item
            cart.items[item] = item_data['quantity']
        print(f'Printing for debug :')
        for item,quantity in cart.items.items():
            print(f'item : {item.name} : quantity : {quantity}')
        print(cart.calculate_total_price())
        return cart
    
    def items_to_list(self):
        item_list = []
        for item, quantity in self.items.items():
            item_list.append((f'item name : {item.name}', f'item price : {item.unit_price}',f'Quantity : {quantity}',f'Total Price : {item.total_price(quantity=quantity)}'))
        return item_list  

    def save_to_database(self):
        first_item = next(iter(self.items.keys()))
        eatery_name = first_item.eatery
        db.order.insert_one({
            "user" : current_user.name,
            "contact_details" : current_user.phone_number,
            "item_details" : self.items_to_list(),
            "eatery_name" : eatery_name,
            "mode_of_payment" : self.mode_of_payment,
            "grand_total" : self.grand_total,
            "status":"pending"
        })

    def validate_eatery(self):
        eateries = {item.eatery for item in self.items.keys()}
        if len(eateries)>1:
            raise ValidationError('Please choose all items from the same eatery!')

class Eatery():
    def __init__(self,name,manager_name,phone_number,email_id,username,description,working_hours,code = None,password=None,password_hash=None,user_id=None, location = None):
        self.name = name
        self.manager_name = manager_name
        self.phone_number = phone_number
        self.email_id = email_id
        self.username = username
        self.password_hash = password_hash or bcrypt.generate_password_hash(password) 
        self.user_id = user_id
        self.code = code
        self.description = description
        self.working_hours = working_hours
        self.home_page_pic_name = self.get_home_page_pic_name(name = self.name)
        self.location = location

    @staticmethod
    def find_by_name(name):
        eatery_data = db.eatery.find_one({"name": name})
        if eatery_data:
            return Eatery(name=eatery_data['name'],
                          manager_name = eatery_data['manager_name'],
                          phone_number=eatery_data['phone_number'],
                          email_id = eatery_data['email_id'],
                          username = eatery_data['username'],
                          password_hash=eatery_data['password'],
                          working_hours=eatery_data['working_hours'],
                          description= eatery_data['description'],
                          location = eatery_data['location'],
                          user_id = str(eatery_data['_id']))
        else:
            return None
    
    @staticmethod
    def get_home_page_pic_name(name):
        words = name.split(" ")
        #pic_name = "".join(words)
        pic_name = "_".join(words)
        pic_name += ".jpg"
        return pic_name
