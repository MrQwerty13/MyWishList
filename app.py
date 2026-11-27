from flask import Flask, abort, send_from_directory

from api import api
from config import BASE, BOXES

app = Flask(__name__, static_folder="static", static_url_path="/static")
app.register_blueprint(api)


def page(name):
    return send_from_directory(BASE / "pages", name)


# ---------- страницы ----------
@app.route("/")
def index():
    return page("index.html")


@app.route("/list/<box>")
def list_page(box):
    if box not in BOXES:
        abort(404)
    return page("list.html")


@app.route("/bought")
def bought_page():
    return page("bought.html")


@app.route("/contacts")
def contacts_page():
    return page("contacts.html")


if __name__ == "__main__":
    app.run()
