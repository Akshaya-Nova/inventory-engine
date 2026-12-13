import pytest

from inventory import ElectronicItem, Inventory, Item, PerishableItem
from inventory.exceptions import StorageError, ValidationError
from inventory.storage import (load_csv, load_inventory, load_json, save_csv,
                               save_inventory, save_json)


@pytest.fixture
def items():
    return [
        Item("A1", "Notebook", 45.5, 20),
        PerishableItem("F1", "Milk", 30, 10, "2099-01-01"),
        ElectronicItem("E1", "USB cable", 199, 8, 12),
    ]


def snapshot(items):
    return [i.to_dict() for i in items]


def test_json_round_trip(tmp_path, items):
    path = tmp_path / "inv.json"
    save_json(items, path)
    assert snapshot(load_json(path)) == snapshot(items)


def test_csv_round_trip(tmp_path, items):
    path = tmp_path / "inv.csv"
    save_csv(items, path)
    loaded = load_csv(path)
    assert snapshot(loaded) == snapshot(items)
    assert isinstance(loaded[1], PerishableItem)


def test_inventory_save_and_load_by_extension(tmp_path, items):
    inv = Inventory()
    for item in items:
        inv.add_item(item)
    for name in ("inv.json", "inv.csv"):
        save_inventory(inv, tmp_path / name)
        assert len(load_inventory(tmp_path / name)) == 3


def test_unsupported_extension(tmp_path):
    with pytest.raises(StorageError):
        save_inventory(Inventory(), tmp_path / "inv.txt")
    with pytest.raises(StorageError):
        load_inventory(tmp_path / "inv.txt")


def test_missing_file(tmp_path):
    with pytest.raises(StorageError, match="not found"):
        load_json(tmp_path / "missing.json")


def test_malformed_json(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("{oops", encoding="utf-8")
    with pytest.raises(StorageError, match="not valid JSON"):
        load_json(path)


def test_json_must_be_a_list(tmp_path):
    path = tmp_path / "obj.json"
    path.write_text("{}", encoding="utf-8")
    with pytest.raises(StorageError):
        load_json(path)


def test_bad_item_in_file(tmp_path):
    path = tmp_path / "bad_item.json"
    path.write_text('[{"type": "Item", "sku": "A1"}]', encoding="utf-8")
    with pytest.raises(ValidationError):
        load_json(path)


def test_write_to_missing_folder(tmp_path, items):
    with pytest.raises(StorageError):
        save_json(items, tmp_path / "no-such-folder" / "inv.json")
    with pytest.raises(StorageError):
        save_csv(items, tmp_path / "no-such-folder" / "inv.csv")
