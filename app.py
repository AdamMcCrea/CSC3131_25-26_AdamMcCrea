import os

from flask import render_template, abort
from sqlalchemy import text

from config import app, db
from security.logger import critical_logger


@app.route("/")
def home():
    """route for initial (home) page"""
    return render_template("home.html")


if __name__ == "__main__":
    # printing server url if flask url fails to print but app works
    print(">>>Flask running on http://127.0.0.1:5000/")
    with app.app_context():
        # checking if DB connected
        try:
            result = db.session.execute(text("SELECT NOW();")).fetchone()
            if result:
                print("Database connected:", result[0])
        except Exception as e:
            critical_logger.critical(f"Database failed to connect - {e}")
            abort(500)

    # reads port of app and runs app listens on app network interfaces, scalability could be improved by
    # using production gunicorn server, but this must be started in CMD
    port = int(os.environ.get("PORT", 5000))
    app.run(host="127.0.0.1", port=port, debug=False)
