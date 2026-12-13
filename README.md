# inventory-engine

An object-oriented inventory management engine in Python.

## Concepts demonstrated
- **Inheritance:** `PerishableItem` and `ElectronicItem` extend `Item` (`models.py`).
- **Encapsulation:** item data lives in private attributes; stock and price change only through validated methods.
- **Polymorphism:** `total_value()` and `describe()` behave differently per item type (expired perishables are worth 0).
- **Custom exceptions:** `ValidationError`, `DuplicateItemError`, `ItemNotFoundError`, `InsufficientStockError`, `StorageError`, all inheriting from `InventoryError` (`exceptions.py`).
- **File I/O:** save and load the whole inventory as JSON or CSV (`storage.py`).
- **Tests:** pytest with a coverage gate of at least 80% (`tests/`).

## Project layout
```
src/inventory/   exceptions.py, models.py, manager.py, storage.py
tests/           test_models.py, test_inventory.py, test_storage.py
examples/        demo.py
data/            sample JSON and CSV written by the demo
```

## Install and run
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[dev]"
python examples/demo.py
```

## Run the tests with coverage
```bash
pytest
```
The run fails if coverage drops below 80%.

## Quick example
```python
from inventory import Inventory, Item, InventoryError

inv = Inventory()
inv.add_item(Item("B-100", "Notebook", 45.5, 20))
inv.sell("B-100", 5)
try:
    inv.sell("B-100", 100)
except InventoryError as exc:
    print(exc)
```
