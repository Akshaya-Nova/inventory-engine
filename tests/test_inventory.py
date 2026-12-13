from datetime import date

import pytest

from inventory import (DuplicateItemError, InsufficientStockError, Inventory,
                       Item, ItemNotFoundError, PerishableItem)


@pytest.fixture
def inv():
    inventory = Inventory()
    inventory.add_item(Item("B1", "Blue Pen", 10, 4))
    inventory.add_item(Item("A1", "Notebook", 50, 10))
    inventory.add_item(PerishableItem("F1", "Milk", 20, 5, "2026-01-10"))
    return inventory


def test_add_and_duplicate(inv):
    assert len(inv) == 3
    with pytest.raises(DuplicateItemError):
        inv.add_item(Item("A1", "Other", 1, 1))


def test_items_are_sorted_by_sku(inv):
    assert [i.sku for i in inv.items()] == ["A1", "B1", "F1"]


def test_get_and_remove(inv):
    assert inv.get_item("A1").name == "Notebook"
    inv.remove_item("A1")
    assert len(inv) == 2
    with pytest.raises(ItemNotFoundError):
        inv.get_item("A1")
    with pytest.raises(ItemNotFoundError):
        inv.remove_item("nope")


def test_sell_and_restock(inv):
    inv.sell("A1", 4)
    inv.restock("A1", 1)
    assert inv.get_item("A1").quantity == 7
    with pytest.raises(InsufficientStockError):
        inv.sell("A1", 100)


def test_search_and_low_stock(inv):
    assert [i.sku for i in inv.search("PEN")] == ["B1"]
    assert inv.search("zzz") == []
    assert [i.sku for i in inv.low_stock(5)] == ["B1", "F1"]


def test_total_value_with_polymorphism(inv):
    # 10*4 + 50*10 + milk (20*5 = 100 if fresh, 0 if expired)
    assert inv.total_value(date(2026, 1, 1)) == 640.0
    assert inv.total_value(date(2026, 2, 1)) == 540.0
