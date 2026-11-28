from flask import Flask, send_from_directory

from api import api
from config import BASE

app = Flask(__name__, static_folder="static", static_url_path="/static")
app.register_blueprint(api)


def page(name):
    return send_from_directory(BASE / "pages", name)


# ---------- страницы ----------
@app.route("/")
def index():
    return page("index.html")


@app.route("/bought")
def bought_page():
    return page("bought.html")


@app.route("/contacts")
def contacts_page():
    return page("contacts.html")


@app.route("/rules")
def rules_page():
    return page("rules.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)
