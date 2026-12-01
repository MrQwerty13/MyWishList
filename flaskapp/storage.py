import json
import os
import tempfile

from .config import BOUGHT_FILE, CONTACTS_FILE, EVENTS_DIR

LEGACY_BOXES = {"birthday": "день рождения"}


def list_events():
    """Все события: каждый txt-файл в events/ — один вишлист."""
    if not EVENTS_DIR.is_dir():
        return []
    events = []
    for path in EVENTS_DIR.glob("*.txt"):
        stem = path.stem
        if not stem.strip():
            continue
        title = stem.strip()
        events.append({"id": stem, "title": title[0].upper() + title[1:], "file": path})
    events.sort(key=lambda event: event["id"].casefold())
    return events


def get_event(box):
    if not isinstance(box, str) or not box:
        return None
    return next((event for event in list_events() if event["id"] == box), None)


def create_event(title):
    if get_event(title) is not None:
        return None
    for event in list_events():
        if event["id"].casefold() == title.casefold():
            return None
    EVENTS_DIR.mkdir(parents=True, exist_ok=True)
    path = EVENTS_DIR / f"{title}.txt"
    path.write_text(
        "# Формат строки: 1 | Название | url:https://ссылка-на-товар\n",
        encoding="utf-8",
    )
    return {"id": title, "title": title[0].upper() + title[1:]}


def split_line(line, n):
    parts = [p.strip() for p in line.split("|")]
    return (parts + [""] * n)[:n]


def clean_link(link):
    if link and not link.startswith(("http://", "https://")):
        link = "https://" + link
    return link


def read_gifts(box):
    """Строка файла: 1 | Название | url:https://..."""
    event = get_event(box)
    if event is None:
        return []
    path = event["file"]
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


def _write_gift_lines(path, lines):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as temp_file:
            temp_file.writelines(lines)
        os.replace(temp_name, path)
    except Exception:
        if os.path.exists(temp_name):
            os.unlink(temp_name)
        raise


def add_gift(box, name, link):
    event = get_event(box)
    if event is None:
        return None
    path = event["file"]
    gifts = read_gifts(box)
    number = max((gift["num"] for gift in gifts), default=0) + 1
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True) if path.exists() else []
    if lines and not lines[-1].endswith(("\n", "\r")):
        lines[-1] += "\n"
    lines.append(f"{number} | {name} | url:{link}\n")
    _write_gift_lines(path, lines)
    return {"id": f"{box}-{number}", "num": number, "name": name, "link": link}


def delete_gift(box, number):
    event = get_event(box)
    if event is None:
        return False
    path = event["file"]
    if not path.exists():
        return False
    kept_lines = []
    removed = False
    for raw in path.read_text(encoding="utf-8").splitlines(keepends=True):
        line = raw.strip()
        parts = [part.strip() for part in line.split("|")]
        if parts and parts[0].isdigit() and int(parts[0]) == number:
            removed = True
        else:
            kept_lines.append(raw)
    if removed:
        _write_gift_lines(path, kept_lines)
    return removed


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


def migrate_legacy_bought():
    """Переносит записи из старого формата (box «birthday») в новые события."""
    bought = load_bought()
    if not bought:
        return
    changed = False
    for key in list(bought):
        entry = bought[key]
        new_box = LEGACY_BOXES.get(entry.get("box"))
        if new_box is None or get_event(new_box) is None:
            continue
        if "-" not in key:
            continue
        number = key.split("-", 1)[1]
        new_key = f"{new_box}-{number}"
        del bought[key]
        entry["box"] = new_box
        bought.setdefault(new_key, entry)
        changed = True
    if changed:
        save_bought(bought)


def read_contacts():
    items = []
    if CONTACTS_FILE.exists():
        for raw in CONTACTS_FILE.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            label, value, link = split_line(line, 3)
            if label and value:
                items.append({"label": label, "value": value, "link": link})
    return items
