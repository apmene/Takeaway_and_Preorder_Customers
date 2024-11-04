from flask_wtf import FlaskForm
from wtforms import StringField,PasswordField,SubmitField,IntegerField, RadioField, HiddenField, FieldList, FormField,FloatField
from wtforms.validators import Length, EqualTo, DataRequired, ValidationError,NumberRange
from takeaway.models import User

class RegisterForm(FlaskForm):

    name = StringField(label="Full Name : ", validators=[Length(min=2, max=50), DataRequired()])
    phone_number = StringField(label="Phone Number : ", validators=[Length(min = 10, max = 10), DataRequired()])
    username = StringField(label="Username : ", validators=[Length(min=2, max=20), DataRequired()])
    bits_id = StringField(label="BITS ID : ", validators=[Length(min = 13, max = 13), DataRequired()])
    password1 = PasswordField(label="Password : ", validators=[Length(min = 2),DataRequired()])
    password2 = PasswordField(label="Confirm Password : ", validators=[EqualTo('password1'), DataRequired()])
    submit = SubmitField(label="Create Account")

    def validate_username(self,username_to_check):
        user = User.find_by_username(username = username_to_check.data)
        if user:
            raise ValidationError('Username already exists! Please try a different username.')
    
    def validate_bits_id(self,bits_id_to_check):
        user = User.find_by_bits_id(bits_id=bits_id_to_check.data)
        if user:
            raise ValidationError('Account associated with this BITS ID already exists! Only one account per BITS ID is allowed.')
        
    def validate_phone_number(self,phone_number_to_check):
        user = User.find_by_phone_number(phone_number=phone_number_to_check.data)
        if user:
            raise ValidationError('Account associated with this phone number already exists! Only one account per phone number is allowed.')
        


class LoginForm(FlaskForm):
    username = StringField(label="Username : ", validators=[Length(min=2, max=20), DataRequired()])
    password = PasswordField(label="Password : ", validators=[Length(min = 2),DataRequired()])
    submit = SubmitField(label="Sign In")

class PasswordResetForm(FlaskForm):
    username = StringField(label="Username : ", validators=[Length(min=2, max=20), DataRequired()])
    password1 = PasswordField(label="New Password : ", validators=[Length(min = 2),DataRequired()])
    password2 = PasswordField(label="Confirm New Password : ", validators=[EqualTo('password1'), DataRequired()])
    submit = SubmitField(label="Save Changes")

class ItemForm(FlaskForm):
    item_name = StringField(label='Item Name', validators=[DataRequired()], render_kw={'readonly': True})
    item_price = FloatField(label='item price', validators=[DataRequired()], render_kw={'readonly': True})
    item_id = HiddenField(label='item id',validators=[DataRequired()])
    item_description = StringField(label='item description', validators=[DataRequired()], render_kw={'readonly':True})
    item_eatery = HiddenField(label="item eatery", validators=[DataRequired()])
    quantity = IntegerField(label='Quantity',default = 0,validators=[NumberRange(min=0, max=10, message="Value must be between 0 and 10.")])
    add_to_cart = SubmitField(label='Add to Cart')

class MenuForm(FlaskForm):
    items = FieldList(FormField(ItemForm), min_entries=0)

    def clear_items(self):
        while len(self.items) > 0:
            self.items.pop_entry()
            
class CartOrderForm(FlaskForm):
    mode_of_payment=RadioField(label='Choose method of payment : ', choices=[('cash_on_delivery','Cash On Delivery'), ('debit_card','Debit Card'),('swd_pay','SWDPay'),('upi','UPI')], validators = [DataRequired()])
    submit = SubmitField(label='Place Order')

    def validate_eatery(self,cart):
        eateries = {item.eatery for item in cart.items.keys()}
        if len(eateries)>1:
            raise ValidationError('Please choose all items from the same eatery!')
