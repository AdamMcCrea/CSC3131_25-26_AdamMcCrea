from flask import Flask

app = Flask(__name__, template_folder="./templates")

app.config["SECRET_KEY"] = "EXAMPLE, CHANGE LATER"
app.config["SERVER_NAME"] = "127.0.0.1"

