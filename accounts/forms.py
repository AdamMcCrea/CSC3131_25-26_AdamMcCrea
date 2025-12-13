from flask_wtf import FlaskForm
from wtforms.fields.simple import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo


# Form used to login, takes email / username, values compared to DB contents
class LoginForm(FlaskForm):
    email_or_username = StringField(validators=[DataRequired()])
    password = PasswordField(validators=[DataRequired()])

    submit = SubmitField()


# Form used for registration, takes email, username, password, uses data to make account and store in DB
class RegistrationForm(FlaskForm):
    email = StringField(
        validators=[DataRequired(), Email(message="Email must be valid")]
    )
    username = StringField(validators=[DataRequired()])
    password = PasswordField(validators=[DataRequired()])
    confirm_password = PasswordField(
        validators=[
            DataRequired(),
            EqualTo("password", message="Both passwords must be equal!"),
        ]
    )
    submit = SubmitField()
