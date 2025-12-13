from flask_wtf import FlaskForm
from wtforms.fields.simple import StringField, SubmitField
from wtforms.validators import DataRequired


# Form used to search through all songs stored in DB, based on song / artist name, and genre
class SongSearch(FlaskForm):
    search = StringField(validators=[DataRequired()])

    submit = SubmitField()
