from takeaway import app
from flask import render_template, send_from_directory, redirect, url_for, request
from takeaway.forms import RegisterForm
from takeaway.models import User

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


@app.route('/')
def first_page():
    return render_template('first_page.html')

@app.route('/register', methods=['GET','POST'])
def register_page():
    form = RegisterForm()
    if form.validate_on_submit():
        #print('Form validated!')
        user = User(name = form.name.data, phone_number = form.phone_number.data,bits_id= form.bits_id.data, username = form.username.data,password = form.password1.data)
        user.save_to_database()
        return redirect(url_for('success_page'))
    else:
        if request.method == 'POST':
            #print('Form validation failed')
            #print(form.errors)
            return redirect(url_for('failure_page'))
    return render_template('user_sign_up_form.html', form = form)


@app.route('/register/success')
def success_page():
    return render_template('success.html')

@app.route('/register/failure')
def failure_page():
    return 'Registration Unsuccesful'
