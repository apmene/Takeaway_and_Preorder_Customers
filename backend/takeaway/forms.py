from flask_wtf import FlaskForm
from wtforms import StringField,PasswordField,SubmitField
from wtforms.validators import Length, EqualTo, Email, DataRequired

class RegisterForm(FlaskForm):
    name = StringField(label="Full Name : ", validators=[Length(min=2, max=50), DataRequired()])
    phone_number = StringField(label="Phone Number : ", validators=[Length(min = 10, max = 10), DataRequired()])
    username = StringField(label="Username : ", validators=[Length(min=2, max=20), DataRequired()])
    bits_id = StringField(label="BITS ID : ", validators=[Length(min = 12, max = 12), DataRequired()])
    password1 = PasswordField(label="Password : ", validators=[Length(min = 2),DataRequired()])
    password2 = PasswordField(label="Confirm Password : ", validators=[EqualTo('password1'), DataRequired()])
    submit = SubmitField(label="Create Account")
