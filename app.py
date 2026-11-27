import json
import os
import threading
import time
from pathlib import Path

from flask import Flask, abort, jsonify, request, send_from_directory

BASE = Path(__file__).resolve().parent
BOUGHT_FILE = BASE / "bought.json"
CONTACTS_FILE = BASE / "contacts.txt"
BOXES = {
    "birthday": {"title": "День рождения", "file": BASE / "birthday.txt"},
    "newyear": {"title": "Новый год", "file": BASE / "newyear.txt"},
}

app = Flask(__name__, static_folder="static", static_url_path="/static")
lock = threading.Lock()


# ---------- чтение файлов ----------
def split_line(line, n):
    parts = [p.strip() for p in line.split("|")]
    return (parts + [""] * n)[:n]


def clean_link(link):
    if link and not link.startswith(("http://", "https://")):
        link = "https://" + link
    return link


def read_gifts(box):
    """Строка файла: 1 | Название | url:https://..."""
    path = BOXES[box]["file"]
    if not path.exists():
        return []
    gifts, seen = [], set()
    for n, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        num = int(parts.pop(0)) if parts[0].isdigit() else n
        if not parts or not parts[0]:
            continue
        name, link = parts[0], ""
        for p in parts[1:]:
            if p.lower().startswith("url:"):
                link = clean_link(p[4:].strip())
        gid = f"{box}-{num}"
        if gid in seen:  # повторяющийся номер игнорируется
            continue
        seen.add(gid)
        gifts.append({"id": gid, "num": num, "name": name, "link": link})
    return sorted(gifts, key=lambda g: g["num"])


def load_bought():
    if not BOUGHT_FILE.exists():
        return {}
    try:
        return json.loads(BOUGHT_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def save_bought(data):
    tmp = BOUGHT_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, BOUGHT_FILE)


# ---------- страницы ----------
def page(name):
    return send_from_directory(BASE / "pages", name)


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


# ---------- API ----------
@app.route("/api/gifts/<box>")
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


@app.route("/api/buy", methods=["POST"])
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


@app.route("/api/bought")
def api_bought():
    items = sorted(load_bought().values(), key=lambda x: x["at"], reverse=True)
    for i in items:
        i["box_title"] = BOXES.get(i["box"], {}).get("title", i["box"])
    return jsonify(items)


@app.route("/api/contacts")
def api_contacts():
    items = []
    if CONTACTS_FILE.exists():
        for raw in CONTACTS_FILE.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            label, value, link = split_line(line, 3)
            if label and value:
                items.append({"label": label, "value": value, "link": link})
    return jsonify(items)


if __name__ == "__main__":
    app.run()
