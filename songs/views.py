from flask import Blueprint, render_template
from flask_login import login_required
from socks import method
from sqlalchemy import or_

from config import Song
from songs.forms import SongSearch

songs_bp = Blueprint("songs", __name__, template_folder="templates")

@login_required
@songs_bp.route("/songs",  methods=["GET", "POST"])
def songs():

    form = SongSearch()
    songs = Song.query.all()
    search=False

    if form.validate_on_submit():
        songs = Song.query.filter(or_(Song.title.ilike(f"{form.search.data}"),
                                      Song.artist.ilike(f"{form.search.data}"))).all()
        search=True

        return render_template("songs/songs.html", songs=songs, form=form, search=search)

    return render_template("songs/songs.html", songs=songs, form=form, search=search)


# @login_required
# @songs_bp.route("/save", methods=["GET", "POST"])
# def save():
#
#
# @login_required
# @songs_bp.route("/save", methods=["GET", "POST"])
# def play():
#
# @login_required
# @songs_bp.route("/skip", methods=["GET", "POST"])
# def skip():
#
#
# @login_required
# @songs_bp.route("/skip", methods=["GET", "POST"])
# def back_skip():





