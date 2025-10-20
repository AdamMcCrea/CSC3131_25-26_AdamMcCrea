from flask_wtf import FlaskForm
from wtforms.fields.simple import StringField, SubmitField
from wtforms.validators import DataRequired


class SongSearch(FlaskForm):
    search = StringField(validators=[DataRequired()])

    submit = SubmitField()

