import threading
import time

from flask import Blueprint, abort, jsonify, request

from config import BOXES
from storage import load_bought, read_contacts, read_gifts, save_bought

api = Blueprint("api", __name__, url_prefix="/api")
lock = threading.Lock()


@api.route("/gifts/<box>")
def api_gifts(box):
    if box not in BOXES:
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
    return jsonify({"title": BOXES[box]["title"], "total": total, "gifts": gifts})


@api.route("/buy", methods=["POST"])
def api_buy():
    data = request.get_json(silent=True) or {}
    box, gid = data.get("box"), data.get("id")
    by = str(data.get("by", "")).strip()[:40]
    if box not in BOXES:
        return jsonify(error="Неизвестная коробка"), 400
    if not by:
        return jsonify(error="Напиши своё имя"), 400
    gift = next((g for g in read_gifts(box) if g["id"] == gid), None)
    if not gift:
        return jsonify(error="Такого подарка нет в списке"), 404
    with lock:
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
        i["box_title"] = BOXES.get(i["box"], {}).get("title", i["box"])
    return jsonify(items)


@api.route("/contacts")
def api_contacts():
    return jsonify(read_contacts())
