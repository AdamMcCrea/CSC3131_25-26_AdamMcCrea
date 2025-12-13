from flask_wtf import FlaskForm
from wtforms.fields.simple import StringField, SubmitField
from wtforms.validators import DataRequired


# Form to add a new playlist to user account
class AddForm(FlaskForm):
    name = StringField(validators=[DataRequired()])

    submit = SubmitField()
