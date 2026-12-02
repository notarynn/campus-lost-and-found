"""Command-line campus lost and found tracker backed by CSV files."""

import csv
from datetime import datetime
from pathlib import Path

LOST_FILE = Path("lost_items.csv")
FOUND_FILE = Path("found_items.csv")
FIELDS = ["id", "name", "category", "location", "date", "description", "contact", "status"]


def load_records(path):
    if not path.exists():
        return []
    with path.open("r", newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def save_records(path, records):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(records)


def get_date():
    while True:
        value = input("Date (YYYY-MM-DD): ").strip()
        try:
            datetime.strptime(value, "%Y-%m-%d")
            return value
        except ValueError:
            print("Invalid date. Please use YYYY-MM-DD.")


def make_id(path, kind):
    prefix = "L" if kind == "Lost" else "F"
    existing = {row["id"] for row in load_records(path)}
    number = 1
    while f"{prefix}{number:03d}" in existing:
        number += 1
    return f"{prefix}{number:03d}"


def add_item(kind):
    path = LOST_FILE if kind == "Lost" else FOUND_FILE
    print(f"\n--- Report {kind} Item ---")
    item = {
        "id": make_id(path, kind),
        "name": input("Item name: ").strip(),
        "category": input("Category: ").strip(),
        "location": input("Location: ").strip(),
        "description": input("Description: ").strip(),
        "date": get_date(),
        "contact": input("Contact: ").strip(),
        "status": kind,
    }
    if any(not item[key] for key in ("name", "category", "location", "description", "contact")):
        print("All fields are required. No record was saved.")
        return
    records = load_records(path)
    records.append(item)
    save_records(path, records)
    print(f"Item saved. ID: {item['id']}")


def display(records):
    if not records:
        print("No records found.")
        return
    for item in records:
        print("-" * 40)
        for key in FIELDS:
            print(f"{key.title()}: {item.get(key, '')}")


def search_items():
    records = load_records(LOST_FILE) + load_records(FOUND_FILE)
    fields = {"1": "name", "2": "category", "3": "location", "4": "status"}
    print("\n1. Search by name\n2. Search by category\n3. Search by location\n4. Search by status")
    choice = input("Enter choice: ").strip()
    if choice not in fields:
        print("Invalid choice.")
        return
    term = input("Enter search value: ").strip().lower()
    display([row for row in records if term in row.get(fields[choice], "").lower()])


def similarity(first, second):
    words_a, words_b = set(first.lower().split()), set(second.lower().split())
    union = words_a | words_b
    return len(words_a & words_b) / len(union) if union else 0


def match_items():
    lost, found = load_records(LOST_FILE), load_records(FOUND_FILE)
    if not lost or not found:
        print("Both lost and found records are needed to find matches.")
        return
    found_match = False
    for item_a in lost:
        for item_b in found:
            score = 0
            for field, points in (("name", 30), ("category", 20), ("location", 20)):
                if item_a[field].lower() == item_b[field].lower():
                    score += points
            score += int(similarity(item_a["description"], item_b["description"]) * 20)
            if item_a["date"] == item_b["date"]:
                score += 10
            if score >= 40:
                found_match = True
                kind = "Strong" if score >= 80 else "Possible" if score >= 60 else "Weak"
                print(f"\nMatch score: {score}% ({kind})")
                print(f"Lost item: {item_a['id']} - {item_a['name']}")
                print(f"Found item: {item_b['id']} - {item_b['name']}")
    if not found_match:
        print("No possible matches found.")
    print("A score is only a suggestion; verify ownership before returning an item.")


def update_status():
    item_id = input("Enter item ID: ").strip().upper()
    statuses = {"1": "Claimed", "2": "Returned", "3": "Lost", "4": "Found"}
    print("1. Claimed\n2. Returned\n3. Still Lost\n4. Still Found")
    choice = input("Choose: ").strip()
    if choice not in statuses:
        print("Invalid choice.")
        return
    for path in (LOST_FILE, FOUND_FILE):
        records = load_records(path)
        for row in records:
            if row["id"] == item_id:
                row["status"] = statuses[choice]
                save_records(path, records)
                print("Status updated.")
                return
    print("Item not found.")


def statistics():
    lost, found = load_records(LOST_FILE), load_records(FOUND_FILE)
    all_items = lost + found
    print(f"\nTotal lost items: {len(lost)}")
    print(f"Total found items: {len(found)}")
    print(f"Total records: {len(all_items)}")
    print(f"Returned items: {sum(row['status'] == 'Returned' for row in all_items)}")
    print(f"Claimed items: {sum(row['status'] == 'Claimed' for row in all_items)}")
    categories = {}
    for row in all_items:
        categories[row["category"]] = categories.get(row["category"], 0) + 1
    print("\nCategory counts:")
    for category, count in sorted(categories.items()):
        print(f"{category}: {count}")


def location_report():
    all_items = load_records(LOST_FILE) + load_records(FOUND_FILE)
    locations = {}
    for row in all_items:
        locations[row["location"]] = locations.get(row["location"], 0) + 1
    print(f"\nTotal records: {len(all_items)}\nReported locations:")
    for place, count in sorted(locations.items()):
        print(f"{place}: {count}")


def remove_item():
    item_id = input("Enter item ID to remove: ").strip().upper()
    for path in (LOST_FILE, FOUND_FILE):
        records = load_records(path)
        remaining = [row for row in records if row["id"] != item_id]
        if len(remaining) != len(records):
            save_records(path, remaining)
            print("Item removed.")
            return
    print("Item not found.")


def menu():
    actions = {
        "1": lambda: add_item("Lost"),
        "2": lambda: add_item("Found"),
        "3": search_items,
        "4": match_items,
        "5": update_status,
        "6": statistics,
        "7": location_report,
        "8": remove_item,
        "9": lambda: display(load_records(LOST_FILE)),
        "10": lambda: display(load_records(FOUND_FILE)),
    }
    while True:
        print("\n===== CAMPUS LOST & FOUND SYSTEM =====")
        for number, label in (
            ("1", "Report Lost Item"), ("2", "Report Found Item"),
            ("3", "Search Items"), ("4", "Find Possible Matches"),
            ("5", "Update Item Status"), ("6", "View Statistics"),
            ("7", "Generate Location Report"), ("8", "Remove Item"),
            ("9", "View All Lost Items"), ("10", "View All Found Items"),
            ("0", "Exit"),
        ):
            print(f"{number}. {label}")
        choice = input("Enter choice: ").strip()
        if choice == "0":
            print("Thank you for using the system.")
            break
        action = actions.get(choice)
        if action:
            action()
        else:
            print("Invalid choice. Try again.")


if __name__ == "__main__":
    menu()
