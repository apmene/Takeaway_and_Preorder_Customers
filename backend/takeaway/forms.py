from flask_wtf import FlaskForm
from wtforms import StringField,PasswordField,SubmitField,IntegerField, RadioField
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

class FoodKingMenuForm(FlaskForm):
    oreo_shake_quantity = IntegerField(label="how many?",default = 0,validators=[NumberRange(min=0, max=10, message="Value must be between 0 and 10.")])
    masala_dosa_quantity = IntegerField(label="how many?",default = 0,validators=[NumberRange(min=0, max=10, message="Value must be between 0 and 10.")])
    onion_uttapam_quantity = IntegerField(label="how many?",default = 0,validators=[NumberRange(min=0, max=10, message="Value must be between 0 and 10.")])
    paneer_roll_quantity = IntegerField(label="how many?",default = 0,validators=[NumberRange(min=0, max=10, message="Value must be between 0 and 10.")])
    add_to_cart=SubmitField(label="Add to Cart")


class CartOrderForm(FlaskForm):
    mode_of_payment = RadioField(label="Choose Mode of Payment : ", choices=[('1','Cash On Delivery'),('2','UPI'),('3','SWDpay')], validators=[DataRequired()])
    submit = SubmitField(label="Place Order : ")