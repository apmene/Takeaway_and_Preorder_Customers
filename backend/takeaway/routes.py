from takeaway import app
from flask import render_template,redirect, url_for, request, flash
from takeaway.forms import RegisterForm, LoginForm, PasswordResetForm
from takeaway.models import User
from flask_login import login_user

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
        user = User(name = form.name.data, phone_number = form.phone_number.data,bits_id= form.bits_id.data, username = form.username.data,password = form.password1.data)
        user.save_to_database()
        flash(f'You are succesfully logged in as : {user.username}', category = 'success')
        return redirect(url_for('home_page'))
    if form.errors !={}:
        for field, errors in form.errors.items():
            for error in errors:
                flash(f"Error in {field}: {error}", category='error')
    return render_template('user_sign_up_form.html', form = form)


@app.route('/login', methods=['GET','POST'])
def login_page():
    form = LoginForm()
    if form.validate_on_submit():
        attempted_user = User.find_by_username(username = form.username.data)
        if attempted_user:
            if attempted_user.check_password_correction(attempted_password = form.password.data):
                login_user(attempted_user)
                flash(f'You are succesfully logged in as : {attempted_user.username}', category = 'success')
                return redirect(url_for('home_page'))
            else:
                flash('Username and password do not match! Please try again.', category = 'error')
        else:
            flash('User not found', category='error')
    return render_template('user_login_form.html', form = form)
    
@app.route('/passwordreset', methods = ['GET','POST'])
def password_reset_page():
    form = PasswordResetForm()
    if form.validate_on_submit():
        attempted_user = User.find_by_username(username=form.username.data)
        if attempted_user:
            attempted_user.reset_password(username=attempted_user.username, new_plain_text_password=form.password1.data)
            flash('Changes Saved Succesfully!', category='success')
            return redirect(url_for('login_page'))
        else:
            flash('User not found', category='error')
    if form.errors !={}:
        for field, errors in form.errors.items():
            for error in errors:
                flash(f"Error in {field}: {error}", category='error')
    return render_template('user_password_reset_form.html', form = form)
