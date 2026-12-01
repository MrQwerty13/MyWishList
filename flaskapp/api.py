import hmac
import threading
import time
from functools import wraps
from urllib.parse import urlsplit

from flask import Blueprint, abort, jsonify, request, session

from .config import PASS_FILE
from .storage import (
    add_gift,
    create_event,
    delete_gift,
    get_event,
    list_events,
    load_bought,
    read_contacts,
    read_gifts,
    save_bought,
)

api = Blueprint("api", __name__, url_prefix="/api")
lock = threading.Lock()


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin_authenticated"):
            return jsonify(error="Сначала войдите в панель администратора"), 401
        return view(*args, **kwargs)

    return wrapped


def request_data():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def admin_box():
    box = request.args.get("box", "")
    if get_event(box) is None:
        return None
    return box


@api.route("/events")
def api_events():
    events = []
    for event in list_events():
        events.append(
            {
                "id": event["id"],
                "title": event["title"],
                "total": len(read_gifts(event["id"])),
            }
        )
    return jsonify(events)


@api.route("/gifts/<box>")
def api_gifts(box):
    event = get_event(box)
    if event is None:
        abort(404)
    gifts = read_gifts(box)
    bought = load_bought()
    for g in gifts:
        b = bought.get(g["id"])
        g["bought"] = bool(b)
        g["bought_by"] = b["by"] if b else ""
    total = len(gifts)
    limit = request.args.get("limit", type=int)
    if limit:
        gifts = gifts[:limit]
    return jsonify({"title": event["title"], "total": total, "gifts": gifts})


@api.route("/buy", methods=["POST"])
def api_buy():
    data = request_data()
    box, gid = data.get("box"), data.get("id")
    by = str(data.get("by", "")).strip()[:40]
    if get_event(box) is None:
        return jsonify(error="Неизвестная коробка"), 400
    if not by:
        return jsonify(error="Напиши своё имя"), 400
    with lock:
        gift = next((g for g in read_gifts(box) if g["id"] == gid), None)
        if not gift:
            return jsonify(error="Такого подарка нет в списке"), 404
        bought = load_bought()
        if gid in bought:
            return jsonify(error=f"Уже куплено: {bought[gid]['by']}"), 409
        bought[gid] = {"box": box, "name": gift["name"], "by": by, "at": int(time.time())}
        save_bought(bought)
    return jsonify(ok=True)


@api.route("/bought")
def api_bought():
    items = sorted(load_bought().values(), key=lambda x: x["at"], reverse=True)
    for i in items:
        event = get_event(i["box"])
        i["box_title"] = event["title"] if event else i["box"]
    return jsonify(items)


@api.route("/contacts")
def api_contacts():
    return jsonify(read_contacts())


@api.route("/admin/login", methods=["POST"])
def api_admin_login():
    data = request_data()
    password = data.get("password")
    if not isinstance(password, str):
        return jsonify(error="Введите пароль"), 400
    try:
        configured_password = PASS_FILE.read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        return jsonify(error="Файл pass.txt не найден. Создайте его и укажите пароль."), 503
    except OSError:
        return jsonify(error="Не удалось прочитать pass.txt"), 500
    if not configured_password:
        return jsonify(error="Файл pass.txt пуст. Укажите в нём пароль."), 503
    if not hmac.compare_digest(password, configured_password):
        return jsonify(error="Неверный пароль"), 401
    session.clear()
    session["admin_authenticated"] = True
    return jsonify(ok=True)


@api.route("/admin/logout", methods=["POST"])
def api_admin_logout():
    session.clear()
    return jsonify(ok=True)


@api.route("/admin/session")
def api_admin_session():
    return jsonify(authenticated=bool(session.get("admin_authenticated")))


@api.route("/admin/events", methods=["POST"])
@admin_required
def api_admin_create_event():
    data = request_data()
    title = data.get("title")
    if not isinstance(title, str) or not title.strip():
        return jsonify(error="Введите название события"), 400
    title = title.strip()
    if title.lower().endswith(".txt"):
        title = title[:-4].strip()
    if not title:
        return jsonify(error="Введите название события"), 400
    if len(title) > 100:
        return jsonify(error="Название слишком длинное (максимум 100 символов)"), 400
    if title.startswith(".") or title in (".", "..") or any(
        character in title for character in ("/", "\\", "\0")
    ):
        return jsonify(error="Название содержит недопустимые символы"), 400
    if any(ord(character) < 32 for character in title):
        return jsonify(error="Название содержит недопустимые символы"), 400
    event = create_event(title)
    if event is None:
        return jsonify(error="Событие с таким названием уже существует"), 409
    return jsonify(event), 201


@api.route("/admin/gifts")
@admin_required
def api_admin_gifts():
    box = admin_box()
    if box is None:
        return jsonify(error="Событие не найдено"), 400
    return jsonify(read_gifts(box))


@api.route("/admin/gifts", methods=["POST"])
@admin_required
def api_admin_add_gift():
    box = admin_box()
    if box is None:
        return jsonify(error="Событие не найдено"), 400
    data = request_data()
    name = data.get("name")
    link = data.get("link")
    if not isinstance(name, str) or not name.strip():
        return jsonify(error="Введите название подарка"), 400
    name = name.strip()
    if len(name) > 200 or "|" in name or "\n" in name or "\r" in name:
        return jsonify(error="Название должно быть не длиннее 200 символов и без символа |"), 400
    if not isinstance(link, str) or not link.strip():
        return jsonify(error="Введите ссылку на подарок"), 400
    link = link.strip()
    if len(link) > 2048:
        return jsonify(error="Ссылка слишком длинная"), 400
    parsed_link = None
    try:
        parsed_link = urlsplit(link)
        hostname = parsed_link.hostname
    except ValueError:
        hostname = None
    if (
        any(ord(character) < 32 for character in link)
        or parsed_link is None
        or parsed_link.scheme not in ("http", "https")
        or not hostname
    ):
        return jsonify(error="Ссылка должна начинаться с http:// или https://"), 400

    with lock:
        gift = add_gift(box, name, link)
    return jsonify(gift), 201


@api.route("/admin/gifts/<int:number>", methods=["DELETE"])
@admin_required
def api_admin_delete_gift(number):
    box = admin_box()
    if box is None:
        return jsonify(error="Событие не найдено"), 400
    gift_id = f"{box}-{number}"
    with lock:
        bought = load_bought()
        if gift_id in bought:
            return jsonify(error="Нельзя удалить подарок, который уже отметили как купленный"), 409
        if not delete_gift(box, number):
            return jsonify(error="Подарок с таким номером не найден"), 404
    return jsonify(ok=True)
