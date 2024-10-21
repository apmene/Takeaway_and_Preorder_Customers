from flask import render_template
from takeaway import app

@app.route('/')
@app.route('/takeaway')
def start_page():
    return render_template("derived.html") 

@app.route('/takeaway/home')
def home_page():
    return render_template("home.html")  
 
 
@app.route('/takeaway/FoodKing/home')
def fk_home_page():
    return render_template("FoodKing_base.html")

@app.route('/takeaway/FoodKing/Menu')
def fk_menu():
    return render_template("FoodKing_menu.html") 
