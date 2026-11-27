from pathlib import Path

BASE = Path(__file__).resolve().parent
BOUGHT_FILE = BASE / "bought.json"
CONTACTS_FILE = BASE / "contacts.txt"
BOXES = {
    "birthday": {"title": "День рождения", "file": BASE / "birthday.txt"},
    "newyear": {"title": "Новый год", "file": BASE / "newyear.txt"},
}
