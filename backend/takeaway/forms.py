from flask_wtf import FlaskForm
from wtforms import StringField,PasswordField,SubmitField
from wtforms.validators import Length, EqualTo, Email, DataRequired

class RegisterForm(FlaskForm):
    username = StringField(label="Username : ", validators=[Length(min=2, max=20), DataRequired()])
    bits_id = StringField(label="BITS ID : ", validators=[Length(12), DataRequired()])
    password = PasswordField(label="Password : ", validators=[Length(min = 2),DataRequired()])
    submit = SubmitField(label="Create Account")
