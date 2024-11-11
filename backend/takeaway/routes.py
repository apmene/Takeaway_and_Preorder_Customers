from takeaway import app
from flask import render_template,redirect, url_for, request, flash, make_response, session, jsonify
from takeaway.forms import RegisterForm, LoginForm, PasswordResetForm, CartOrderForm,ItemForm,MenuForm
from takeaway.models import User, Item, Cart, Eatery
from flask_login import login_user, current_user, login_required, logout_user
from wtforms.validators import ValidationError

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

@app.route('/takeaway/<string:eatery_name>/home')
@login_required
def eatery_home_page(eatery_name):
    eatery = Eatery.find_by_name(eatery_name) 
    return render_template("eatery_home_page.html", eatery = eatery)

@app.route('/takeaway/<string:eatery_name>/menu', methods=['GET','POST'])
@login_required
def eatery_menu_page(eatery_name):
    print(request.method)
    print(eatery_name)
    menuform =  MenuForm()
    menuform.clear_items()

    eatery = Eatery.find_by_name(eatery_name) 
    items_from_db = Item.find_by_eatery_name(eatery_name=eatery_name)
    #if request.method == 'GET':    
    for item in items_from_db:
        item_form = ItemForm()
        item_form.item_name.data=item['name']
        item_form.item_price.data=item['unit_price']
        item_form.item_id.data = item['item_id']
        item_form.item_description.data = item['description']
        item_form.item_eatery.data = item['eatery']
        menuform.items.append_entry(item_form)

    if request.method == 'POST':
        item_to_add_id = request.form.get("add_to_cart")
        print(item_to_add_id)
        if item_to_add_id:
            index = int(item_to_add_id[-3:]) - 1
            item_data = menuform.items[index]
            print(item_data)
            
            cart = Cart.from_dict(session.get('cart'))
            cart.add_item(item_data=item_data)
            print("added to cart")
            session['cart'] = cart.to_dict()
            print("added to session")
            print("Done adding")

    return render_template("eatery_menu_page.html", menuform = menuform, eatery = eatery) 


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
        cart = Cart()
        session['cart']=cart.to_dict()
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
    if request.method == 'POST': 
        if 'proceed' in request.form:
            try:
                cart.validate_eatery()
            except ValidationError as e:
                flash(str(e), category="error")
                return render_template('view_cart.html', cart=cart)
            session['cart']= cart.to_dict()
            return redirect(url_for('place_order_page'))
        elif 'remove' in request.form:
            print('remove')
            item_to_remove_id = request.form.get("remove")
            item = Item.find_by_item_id(item_id = item_to_remove_id)
            cart.remove_item(item = item)
            flash('Item removed from cart!', category='success')
        elif 'plus' in request.form:
            print('plus')
            item_to_plus_id = request.form.get("plus")
            item = Item.find_by_item_id(item_id = item_to_plus_id)
            cart.increment(item=item)
        elif 'minus' in request.form:
            print('minus')
            item_to_minus_id = request.form.get("minus")
            item = Item.find_by_item_id(item_id = item_to_minus_id)
            cart.decrement(item=item)
        session['cart']= cart.to_dict()
    if cart.grand_total == 0:
        return render_template('empty_cart.html')
    return render_template('view_cart.html', cart = cart)

@app.route('/takeaway/placeorder', methods = ['GET','POST'])    
@login_required
def place_order_page():
    cart_data = session.get('cart')
    cart = Cart.from_dict(cart_data)
    form = CartOrderForm()
    if request.method == 'POST':
        if 'submit' in request.form:
            cart.mode_of_payment = form.mode_of_payment.data
            cart.save_to_database()
            current_user.order_history.append(cart)
            cart.clear_cart()
            session['cart']= cart.to_dict()
            flash('Your Order has been placed successfully!',category="success")
            return redirect(url_for('end_page'))
    return render_template('place_order.html', cart = cart, form = form)

@app.route('/takeaway/orderplaced')
@login_required
def end_page():
    return render_template('end_page.html')