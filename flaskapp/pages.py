from flask import Blueprint, send_from_directory

from .config import BASE

pages = Blueprint("pages", __name__)


def page(name):
    return send_from_directory(BASE / "pages", name)


@pages.route("/")
def index():
    return page("index.html")


@pages.route("/bought")
def bought_page():
    return page("bought.html")


@pages.route("/contacts")
def contacts_page():
    return page("contacts.html")


@pages.route("/rules")
def rules_page():
    return page("rules.html")


@pages.route("/admin")
def admin_page():
    return page("admin.html")
