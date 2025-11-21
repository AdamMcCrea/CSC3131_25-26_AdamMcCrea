from flask_wtf import FlaskForm
from wtforms.fields.simple import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo


class LoginForm(FlaskForm):
    email_or_username = StringField(validators=[DataRequired()])
    password = PasswordField(validators=[DataRequired()])

    submit = SubmitField()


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
