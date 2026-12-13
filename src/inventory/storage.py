"""Saving and loading an inventory as JSON or CSV."""
from __future__ import annotations

import csv
import json
from pathlib import Path

from inventory.exceptions import StorageError
from inventory.manager import Inventory
from inventory.models import item_from_dict

CSV_FIELDS = ["type", "sku", "name", "price", "quantity", "expiry_date", "warranty_months"]


def _read_text(path):
    try:
        return Path(path).read_text(encoding="utf-8")
    except FileNotFoundError:
        raise StorageError(f"file not found: {path}") from None
    except (OSError, UnicodeDecodeError) as exc:
        raise StorageError(f"cannot read {path}: {exc}") from None


def save_json(items, path):
    data = [item.to_dict() for item in items]
    try:
        Path(path).write_text(json.dumps(data, indent=2, sort_keys=True), encoding="utf-8")
    except OSError as exc:
        raise StorageError(f"cannot write {path}: {exc}") from None


def load_json(path):
    try:
        data = json.loads(_read_text(path))
    except json.JSONDecodeError as exc:
        raise StorageError(f"{path} is not valid JSON: {exc}") from None
    if not isinstance(data, list):
        raise StorageError(f"{path} must contain a list of items")
    return [item_from_dict(entry) for entry in data]


def save_csv(items, path):
    try:
        with open(path, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS, restval="", extrasaction="ignore")
            writer.writeheader()
            for item in items:
                writer.writerow(item.to_dict())
    except OSError as exc:
        raise StorageError(f"cannot write {path}: {exc}") from None


def load_csv(path):
    text = _read_text(path)
    reader = csv.DictReader(text.splitlines())
    return [item_from_dict(row) for row in reader]


def save_inventory(inventory, path):
    suffix = Path(path).suffix.lower()
    if suffix == ".json":
        save_json(inventory.items(), path)
    elif suffix == ".csv":
        save_csv(inventory.items(), path)
    else:
        raise StorageError(f"unsupported file type {suffix!r}; use .json or .csv")


def load_inventory(path):
    suffix = Path(path).suffix.lower()
    if suffix == ".json":
        items = load_json(path)
    elif suffix == ".csv":
        items = load_csv(path)
    else:
        raise StorageError(f"unsupported file type {suffix!r}; use .json or .csv")
    inventory = Inventory()
    for item in items:
        inventory.add_item(item)
    return inventory
