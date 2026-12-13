"""Small demo: build an inventory, save it as JSON and CSV, load it back."""
from pathlib import Path

from inventory import ElectronicItem, Inventory, InventoryError, Item, PerishableItem
from inventory.storage import load_inventory, save_inventory


def main():
    inv = Inventory()
    inv.add_item(Item("B-100", "Notebook", 45.5, 20))
    inv.add_item(PerishableItem("F-200", "Milk", 30, 10, "2099-01-01"))
    inv.add_item(ElectronicItem("E-300", "USB cable", 199, 8, 12))

    inv.sell("B-100", 5)
    try:
        inv.sell("E-300", 100)  # more than we have: custom exception
    except InventoryError as exc:
        print(f"Handled error: {exc}")

    for item in inv.items():
        print(item.describe())
    print(f"Total value: {inv.total_value():.2f}")

    out = Path(__file__).resolve().parent.parent / "data"
    out.mkdir(exist_ok=True)
    save_inventory(inv, out / "inventory.json")
    save_inventory(inv, out / "inventory.csv")
    reloaded = load_inventory(out / "inventory.csv")
    print(f"Reloaded {len(reloaded)} items from CSV")


if __name__ == "__main__":
    main()
