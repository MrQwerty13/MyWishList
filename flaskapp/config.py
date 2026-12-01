from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
BOUGHT_FILE = BASE / "bought.json"
CONTACTS_FILE = BASE / "contacts.txt"
PASS_FILE = BASE / "pass.txt"
BOXES = {
    "birthday": {"title": "День рождения", "file": BASE / "birthday.txt"},
}
