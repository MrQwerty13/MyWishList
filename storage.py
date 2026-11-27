import json
import os

from config import BOUGHT_FILE, BOXES, CONTACTS_FILE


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
