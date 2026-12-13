"""The Inventory class: holds items and manages them by SKU."""
from __future__ import annotations

from inventory.exceptions import DuplicateItemError, ItemNotFoundError


class Inventory:
    def __init__(self):
        self._items = {}

    def __len__(self):
        return len(self._items)

    def add_item(self, item):
        if item.sku in self._items:
            raise DuplicateItemError(f"item already exists: {item.sku}")
        self._items[item.sku] = item

    def get_item(self, sku):
        try:
            return self._items[sku]
        except KeyError:
            raise ItemNotFoundError(f"no item with sku {sku!r}") from None

    def remove_item(self, sku):
        self.get_item(sku)
        del self._items[sku]

    def restock(self, sku, amount):
        self.get_item(sku).add_stock(amount)

    def sell(self, sku, amount):
        self.get_item(sku).remove_stock(amount)

    def items(self):
        return [self._items[sku] for sku in sorted(self._items)]

    def search(self, text):
        needle = text.lower()
        return [item for item in self.items() if needle in item.name.lower()]

    def low_stock(self, threshold=5):
        return [item for item in self.items() if item.quantity <= threshold]

    def total_value(self, today=None):
        return round(sum(item.total_value(today) for item in self._items.values()), 2)
