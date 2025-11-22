import os

from flask import render_template, abort
from sqlalchemy import text

from config import app, db
from security.logger import critical_logger


@app.route("/")
def home():
    return render_template("home.html")


if __name__ == "__main__":
    # printing server url if flask fails to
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

    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
