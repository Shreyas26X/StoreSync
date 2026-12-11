"""Command-line version of StoreSync (same logic as the GUI)."""
from barcode import scan_barcode
from inventory import Inventory, InventoryError, format_date, parse_date


def ask(prompt, cast=str):
    while True:
        try:
            return cast(input(prompt).strip())
        except ValueError as err:
            print(err if "valid date" in str(err) else "Please enter a valid value.")


def get_barcode():
    print("Opening camera... (press q to cancel)")
    code = scan_barcode()
    if code:
        print(f"Scanned barcode: {code}")
        return code
    return input("No barcode scanned. Type it instead (blank to cancel): ").strip() or None


def add_item(inv):
    barcode = get_barcode()
    if not barcode:
        return
    known = inv.find_item(barcode)
    if known:
        print(f"Known item: {known.item_name} (cost ₹{known.cost_price}, price ₹{known.selling_price})")
        name, cost, sell = known.item_name, known.cost_price, known.selling_price
    else:
        name = ask("Item name: ")
        cost = ask("Cost price: ", float)
        sell = ask("Selling price: ", float)
    qty = ask("Quantity: ", int)
    mfg = ask("Manufacture date (DD-MM-YYYY): ", parse_date)
    exp = ask("Expiry date (DD-MM-YYYY): ", parse_date)
    try:
        _, created = inv.add_stock(barcode, name, qty, cost, sell, mfg, exp)
        print("New batch created." if created else "Added to the existing batch.")
    except ValueError as err:
        print(f"Error: {err}")


def sell_item(inv):
    barcode = get_barcode()
    if not barcode:
        return
    qty = ask("Quantity to sell: ", int)
    try:
        sale = inv.remove_stock(barcode, qty)
        print(f"Sold {sale.quantity} x {sale.item_name} | Revenue ₹{sale.revenue:.2f} | Profit ₹{sale.profit:.2f}")
    except (InventoryError, ValueError) as err:
        print(f"Error: {err}")


def list_items(inv):
    batches = inv.list_batches()
    if not batches:
        print("Inventory is empty.")
    for b in batches:
        print(f"{b.item_name:<20} stock {b.quantity:<5} price ₹{b.price:<8.2f} "
              f"expires {format_date(b.expiry_date)}  [{b.status}]")


def view_transactions(inv):
    for t in inv.transactions():
        print(f"{t['timestamp']}  {t['action']:<5} {t['item_name']:<20} x{t['quantity']:<4} "
              f"profit ₹{t['profit']:.2f}  {t['details']}")


def run():
    inv = Inventory()
    actions = {1: add_item, 2: sell_item, 3: list_items, 4: view_transactions}
    while True:
        print("\n=== StoreSync ===\n1. Scan and add item\n2. Scan and sell item\n"
              "3. List inventory\n4. View transactions\n5. Exit")
        choice = ask("Choose an option: ", int)
        if choice == 5:
            break
        action = actions.get(choice)
        action(inv) if action else print("Invalid option.")


if __name__ == "__main__":
    run()
