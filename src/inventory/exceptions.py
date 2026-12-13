"""Custom exceptions. Every error in this package inherits from InventoryError."""


class InventoryError(Exception):
    """Base class for all errors raised by this package."""


class ValidationError(InventoryError):
    """Invalid data was given (empty name, negative price, bad date...)."""


class DuplicateItemError(InventoryError):
    """An item with the same SKU already exists."""


class ItemNotFoundError(InventoryError):
    """No item exists with the requested SKU."""


class InsufficientStockError(InventoryError):
    """Tried to remove more stock than is available."""


class StorageError(InventoryError):
    """A file could not be read or written, or its content is unusable."""
