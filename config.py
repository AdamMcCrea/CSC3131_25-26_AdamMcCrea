from flask import Flask
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__, template_folder="./templates")


app.config["SECRET_KEY"] = "EXAMPLE, CHANGE LATER"
app.config["SERVER_NAME"] = "127.0.0.1"

# DB config
app.config["SQLALCHEMY_DATABASE_URI"] = ("mysql+pymysql://avnadmin:AVNS_-epCjblUpmgvSMG_nqt@that-record-"
                                         "adampatchettmccrea-615a.e.aivencloud.com:16458/defaultdb")
app.config["DB_USER"] = "avnadmin"
app.config["DB_PASS"] = "AVNS_-epCjblUpmgvSMG_nqt"
app.config["DB_HOST"] = "that-record-adampatchettmccrea-615a.e.aivencloud.com"
app.config["DB_PORT"] = "16458"
app.config["DB_NAME"] = "defaultdb"

db = SQLAlchemy(app)
migrate = Migrate(app, db)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)


with app.app_context():
    db.create_all()
