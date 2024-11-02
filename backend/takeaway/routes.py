from takeaway import app
from flask import render_template,redirect, url_for, request, flash, make_response, session, jsonify
from takeaway.forms import RegisterForm, LoginForm, PasswordResetForm, FoodKingMenuForm, CartOrderForm
from takeaway.models import User, Item, Cart
from flask_login import login_user, current_user, login_required, logout_user
import json

@app.route('/takeaway/home')
@login_required
def home_page():
    return render_template("home.html")  

@app.route('/takeaway/about')
@login_required
def about_page():
    return render_template('about.html')

@app.route('/takeaway/myprofile')
@login_required
def profile_page():
    return render_template("user_profile.html", user = current_user)

@app.route('/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return redirect(url_for('login_page'))

@app.after_request
def add_header(response):
    response.headers['Cache-Control'] = 'no-store'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

@app.route('/takeaway/FoodKing/home')
@login_required
def fk_home_page():
    return render_template("FoodKing_base.html")

@app.route('/takeaway/FoodKing/Menu', methods=['GET','POST'])
@login_required
def fk_menu():
    form =  FoodKingMenuForm()
    cart = Cart.from_dict(session.get('cart'))
    oreo_shake_quantity = form.oreo_shake_quantity.data
    masala_dosa_quantity = form.masala_dosa_quantity.data
    onion_uttapam_quantity = form.onion_uttapam_quantity.data
    paneer_roll_quantity = form.paneer_roll_quantity.data
    if(oreo_shake_quantity > 0):
        cart.add_item("Oreo Shake",oreo_shake_quantity)
        session['cart'] = cart.to_dict() 
    else:
        cart.remove_item(item = Item(name='Oreo Shake'))
        session['cart'] = cart.to_dict()
    if(masala_dosa_quantity > 0):
        cart.add_item("Masala Dosa",masala_dosa_quantity)
    else:
        cart.remove_item(item = Item(name='Masala Dosa'))
        session['cart'] = cart.to_dict() 
    if(onion_uttapam_quantity > 0):
        cart.add_item("Onion Uttapam",onion_uttapam_quantity)
        session['cart'] = cart.to_dict() 
    else:
        cart.remove_item(item = Item(name='Onion Uttapam'))
        session['cart'] = cart.to_dict()
    if(paneer_roll_quantity > 0):
        cart.add_item("Paneer Roll",paneer_roll_quantity)
        session['cart'] = cart.to_dict()
    else:
        cart.remove_item(item = Item(name='Paneer Roll'))
        session['cart'] = cart.to_dict()
    flash("Item added to cart!", category="success")
    return render_template("FoodKing_menu.html", form = form) 


@app.route('/')
def first_page():
    return redirect(url_for('login_page'))

@app.route('/register', methods=['GET','POST'])
def register_page():
    form = RegisterForm()
    if form.validate_on_submit():
        user = User(name = form.name.data, phone_number = form.phone_number.data,bits_id= form.bits_id.data, username = form.username.data,password = form.password1.data)
        user.save_to_database()
        login_user(user)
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
                cart = Cart()
                session['cart']=cart.to_dict()
                return redirect(url_for('home_page'))
            else:
                flash('Username and password do not match! Please try again.', category = 'error')
        else:
            flash('User not found', category='error')
    print("In Route login to display form")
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



#routes for cart operations
@app.route('/takeaway/viewcart', methods=['GET','POST'])
@login_required
def view_cart_page():
    cart_data = session.get('cart')
    cart = Cart.from_dict(cart_data)
    if cart.grand_total == 0:
        return '<h1>The cart is as empty as your stomach, have something!</h1>'
    form = CartOrderForm()
    if request.method == 'POST':
        cart.mode_of_payment = form.mode_of_payment.data
        cart.save_to_database()
        return redirect(url_for('end_page'))
    if request.method == 'GET':
        return render_template('view_cart.html', cart = cart, form = form)

@app.route('/takeaway/orderconfirmed')
@login_required
def end_page():
    return render_template('end_page.html')