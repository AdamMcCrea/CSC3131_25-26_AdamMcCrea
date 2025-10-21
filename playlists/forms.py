from flask_wtf import FlaskForm
from wtforms.fields.simple import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired


class AddForm(FlaskForm):
    name = StringField(validators=[DataRequired()])

    submit = SubmitField()