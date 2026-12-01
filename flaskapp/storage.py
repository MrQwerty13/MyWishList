import json
import os
import tempfile

from .config import BOUGHT_FILE, BOXES, CONTACTS_FILE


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
    path = BOXES[box]["file"]
    gifts = read_gifts(box)
    number = max((gift["num"] for gift in gifts), default=0) + 1
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True) if path.exists() else []
    if lines and not lines[-1].endswith(("\n", "\r")):
        lines[-1] += "\n"
    lines.append(f"{number} | {name} | url:{link}\n")
    _write_gift_lines(path, lines)
    return {"id": f"{box}-{number}", "num": number, "name": name, "link": link}


def delete_gift(box, number):
    path = BOXES[box]["file"]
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
