from datetime import date

import pytest

from inventory import ElectronicItem, Item, PerishableItem
from inventory.exceptions import InsufficientStockError, ValidationError
from inventory.models import item_from_dict


def test_item_basics():
    item = Item("A1", " Pen ", 10, 5)
    assert item.name == "Pen"
    assert item.total_value() == 50.0
    assert "Pen (A1): 5 @ 10.00" == item.describe()


@pytest.mark.parametrize(
    "args",
    [("", "Pen", 1, 1), ("A1", " ", 1, 1), ("A1", "Pen", -1, 1), ("A1", "Pen", "x", 1),
     ("A1", "Pen", 1, -3), ("A1", "Pen", 1, 2.5), ("A1", "Pen", True, 1)],
)
def test_item_validation(args):
    with pytest.raises(ValidationError):
        Item(*args)


def test_price_setter_validates():
    item = Item("A1", "Pen", 10, 1)
    item.price = 12
    assert item.price == 12.0
    with pytest.raises(ValidationError):
        item.price = -5


def test_stock_changes():
    item = Item("A1", "Pen", 10, 5)
    item.add_stock(3)
    item.remove_stock(8)
    assert item.quantity == 0
    with pytest.raises(InsufficientStockError):
        item.remove_stock(1)
    with pytest.raises(ValidationError):
        item.add_stock(0)


def test_perishable_polymorphism():
    milk = PerishableItem("F1", "Milk", 20, 5, "2026-01-10")
    assert not milk.is_expired(date(2026, 1, 10))
    assert milk.total_value(date(2026, 1, 10)) == 100.0
    assert milk.is_expired(date(2026, 1, 11))
    assert milk.total_value(date(2026, 1, 11)) == 0.0
    assert "expires 2026-01-10" in milk.describe()
    assert milk.expiry_date == date(2026, 1, 10)


def test_perishable_describe_marks_expired():
    assert "[EXPIRED]" in PerishableItem("F1", "Milk", 20, 5, "2000-01-01").describe()


@pytest.mark.parametrize("bad", ["not-a-date", None, 20260101])
def test_perishable_bad_date(bad):
    with pytest.raises(ValidationError):
        PerishableItem("F1", "Milk", 20, 5, bad)


def test_electronic_item():
    cable = ElectronicItem("E1", "Cable", 100, 2, 12)
    assert cable.warranty_months == 12
    assert "12 months warranty" in cable.describe()
    with pytest.raises(ValidationError):
        ElectronicItem("E1", "Cable", 100, 2, -1)


def test_to_dict_and_back():
    items = [
        Item("A1", "Pen", 10, 5),
        PerishableItem("F1", "Milk", 20, 5, "2099-01-01"),
        ElectronicItem("E1", "Cable", 100, 2, 12),
    ]
    for item in items:
        clone = item_from_dict(item.to_dict())
        assert type(clone) is type(item)
        assert clone.to_dict() == item.to_dict()
    assert "Item(sku='A1'" in repr(items[0])


@pytest.mark.parametrize(
    "data",
    [
        "not a dict",
        {"type": "Mystery", "sku": "A1"},
        {"type": "Item", "sku": "A1", "name": "Pen", "price": 1},          # missing quantity
        {"type": "Item", "sku": "A1", "name": "Pen", "price": "abc", "quantity": 1},
        {"type": "Item", "sku": "A1", "name": "Pen", "price": None, "quantity": 1},
    ],
)
def test_item_from_dict_rejects_bad_data(data):
    with pytest.raises(ValidationError):
        item_from_dict(data)
