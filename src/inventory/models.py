"""Item classes. Item is the base class; the others inherit from it."""
from __future__ import annotations

from datetime import date

from inventory.exceptions import InsufficientStockError, ValidationError


def _require_text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{field} must be a non-empty string")
    return value.strip()


def _require_number(value, field):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
        raise ValidationError(f"{field} must be a non-negative number")
    return float(value)


def _require_int(value, field, minimum=0):
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValidationError(f"{field} must be a whole number >= {minimum}")
    return value


class Item:
    """A normal stock item.

    Encapsulation: the data is stored in private attributes (_price, _quantity)
    and can only be changed through methods that validate the new value.
    """

    category = "general"

    def __init__(self, sku, name, price, quantity=0):
        self._sku = _require_text(sku, "sku")
        self._name = _require_text(name, "name")
        self._price = _require_number(price, "price")
        self._quantity = _require_int(quantity, "quantity")

    @property
    def sku(self):
        return self._sku

    @property
    def name(self):
        return self._name

    @property
    def quantity(self):
        return self._quantity

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        self._price = _require_number(value, "price")

    def add_stock(self, amount):
        self._quantity += _require_int(amount, "amount", minimum=1)

    def remove_stock(self, amount):
        amount = _require_int(amount, "amount", minimum=1)
        if amount > self._quantity:
            raise InsufficientStockError(
                f"cannot remove {amount} of {self._sku}: only {self._quantity} in stock"
            )
        self._quantity -= amount

    def total_value(self, today=None):
        return round(self._price * self._quantity, 2)

    def describe(self):
        return f"{self._name} ({self._sku}): {self._quantity} @ {self._price:.2f}"

    def to_dict(self):
        return {
            "type": type(self).__name__,
            "sku": self._sku,
            "name": self._name,
            "price": self._price,
            "quantity": self._quantity,
        }

    def __repr__(self):
        return f"{type(self).__name__}(sku={self._sku!r}, quantity={self._quantity})"


class PerishableItem(Item):
    """An item that expires. Inheritance: reuses Item and adds an expiry date.

    Polymorphism: total_value() and describe() behave differently from Item.
    """

    category = "perishable"

    def __init__(self, sku, name, price, quantity, expiry_date):
        super().__init__(sku, name, price, quantity)
        try:
            self._expiry = date.fromisoformat(expiry_date)
        except (TypeError, ValueError):
            raise ValidationError("expiry_date must be a date like 2027-01-31") from None

    @property
    def expiry_date(self):
        return self._expiry

    def is_expired(self, today=None):
        return self._expiry < (today or date.today())

    def total_value(self, today=None):
        # Expired stock is worth nothing.
        return 0.0 if self.is_expired(today) else super().total_value(today)

    def describe(self):
        text = f"{super().describe()}, expires {self._expiry.isoformat()}"
        return text + " [EXPIRED]" if self.is_expired() else text

    def to_dict(self):
        data = super().to_dict()
        data["expiry_date"] = self._expiry.isoformat()
        return data


class ElectronicItem(Item):
    """An electronic item with a warranty period."""

    category = "electronic"

    def __init__(self, sku, name, price, quantity, warranty_months):
        super().__init__(sku, name, price, quantity)
        self._warranty_months = _require_int(warranty_months, "warranty_months")

    @property
    def warranty_months(self):
        return self._warranty_months

    def describe(self):
        return f"{super().describe()}, {self._warranty_months} months warranty"

    def to_dict(self):
        data = super().to_dict()
        data["warranty_months"] = self._warranty_months
        return data


ITEM_TYPES = {cls.__name__: cls for cls in (Item, PerishableItem, ElectronicItem)}


def item_from_dict(data):
    """Build the right kind of item from a dict (used when loading files)."""
    if not isinstance(data, dict):
        raise ValidationError("each item must be an object with named fields")
    kind = data.get("type")
    cls = ITEM_TYPES.get(kind)
    if cls is None:
        raise ValidationError(f"unknown item type: {kind!r}")
    try:
        common = {
            "sku": data["sku"],
            "name": data["name"],
            "price": float(data["price"]),
            "quantity": int(data["quantity"]),
        }
        if cls is PerishableItem:
            return cls(expiry_date=data["expiry_date"], **common)
        if cls is ElectronicItem:
            return cls(warranty_months=int(data["warranty_months"]), **common)
        return cls(**common)
    except KeyError as exc:
        raise ValidationError(f"missing field: {exc.args[0]}") from None
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"invalid value: {exc}") from None
