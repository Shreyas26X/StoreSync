from database import Database
from barcode import scan_barcode


class Main:
    @staticmethod
    def get_int_input(prompt):
        """Safely get integer input"""
        while True:
            try:
                return int(input(prompt))
            except ValueError:
                print("Please enter a valid number.")

    @staticmethod
    def get_float_input(prompt):
        """Safely get float input"""
        while True:
            try:
                return float(input(prompt))
            except ValueError:
                print("Please enter a valid value.")

    @staticmethod
    def run():
        db = Database()

        while True:
            print("\n=== Inventory Management System ===")
            print("1. Scan and Add Item")
            print("2. Scan and Remove Item")
            print("3. List Items")
            print("4. View Transactions")
            print("5. Exit")

            choice = Main.get_int_input("Choose an option: ")

            if choice == 1:
                print("\nScanning barcode for new item...")
                barcode_data = scan_barcode()

                if not barcode_data:
                    print("No barcode detected.")
                    continue

                print(f"Scanned Barcode: {barcode_data}")
                existing_batches = list(db.collection.find({"barcode": barcode_data}))

                add_to_existing_batch = False

                if existing_batches:
                    item_name = existing_batches[0]["item_name"]
                    print(f"Existing batches found for '{item_name}'.")

                    response = input("Add to existing batch? (yes/no): ").strip().lower()

                    if response == "yes":
                        add_to_existing_batch = True
                        existing_batches.sort(key=lambda x: x["expiry_date"])
                        oldest_batch = existing_batches[0]

                        quantity = Main.get_int_input("Enter additional quantity: ")
                        cost_price = oldest_batch["cost_price"]
                        selling_price = oldest_batch["selling_price"]
                        manufacture_date = oldest_batch["manufacture_date"]
                        expiry_date = oldest_batch["expiry_date"]

                    else:
                        print("Creating a new batch.")
                        quantity = Main.get_int_input("Enter quantity: ")
                        cost_price = existing_batches[0]["cost_price"]
                        selling_price = existing_batches[0]["selling_price"]
                        manufacture_date = input("Enter Manufacture Date (DD-MM-YYYY): ")
                        expiry_date = input("Enter Expiry Date (DD-MM-YYYY): ")

                else:
                    item_name = input("Enter item name: ")
                    quantity = Main.get_int_input("Enter quantity: ")
                    cost_price = Main.get_float_input("Enter cost price: ")
                    selling_price = Main.get_float_input("Enter selling price: ")
                    manufacture_date = input("Enter Manufacture Date (DD-MM-YYYY): ")
                    expiry_date = input("Enter Expiry Date (DD-MM-YYYY): ")

                db.add_item({
                    "barcode": barcode_data,
                    "item_name": item_name,
                    "quantity": quantity,
                    "cost_price": cost_price,
                    "selling_price": selling_price,
                    "manufacture_date": manufacture_date,
                    "expiry_date": expiry_date
                }, add_to_existing_batch)

            elif choice == 2:
                print("\nScanning barcode for item removal...")
                barcode_data = scan_barcode()

                if not barcode_data:
                    print("No barcode detected.")
                    continue

                print(f"Scanned Barcode: {barcode_data}")
                existing_batches = list(db.collection.find({"barcode": barcode_data}))

                if existing_batches:
                    quantity = Main.get_int_input("Enter quantity to remove: ")
                    db.remove_item(barcode_data, quantity)
                else:
                    print("Item not found in inventory.")

            elif choice == 3:
                db.list_items()

            elif choice == 4:
                db.view_transactions()

            elif choice == 5:
                print("Exiting system...")
                break

            else:
                print("Invalid option. Please try again.")


if __name__ == "__main__":
    Main.run()