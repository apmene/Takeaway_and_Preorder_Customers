from flask import Flask
from flask_pymongo import PyMongo
from flask_bcrypt import Bcrypt
from flask_login import LoginManager
app = Flask(__name__)
app.config["MONGO_URI"] = "mongodb+srv://generaluser:takeawaygroup3oops@oops-project-group3-tak.oxke0.mongodb.net/takeaway"
app.config["SECRET_KEY"] = '07a0aae147f3aa3a1dd5ddacf0562858fad33add72d6c4a98b46170c70d50151'    
db = PyMongo(app).db
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
from takeaway import routes
