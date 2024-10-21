from flask import Flask, render_template
from flask_pymongo import PyMongo
app = Flask(__name__)
app.config["MONGO_URI"] = "mongodb+srv://adityapmene:<db_password>@oops-project-group3-tak.oxke0.mongodb.net/?retryWrites=true&w=majority&appName=OOPs-Project-Group3-Takeaway"
#app.config["SECRET_KEY"] = 'f8a86b0236f07c491acb4d39'
db = PyMongo(app).db
 
from takeaway import routes