from pymongo import MongoClient, ASCENDING
from datetime import datetime, timedelta
from tkinter import messagebox


class Database:
    """Handles all database operations for the Inventory System"""

    def __init__(self, db_name="inventory_db"):
        try:
            self.client = MongoClient("mongodb://localhost:27017/")
            self.db = self.client[db_name]
            self.collection = self.db["inventory"]
            self.transactions = self.db["transactions"]

            # Indexing for faster queries
            self.collection.create_index([("barcode", ASCENDING)])
            self.collection.create_index([("expiry_date", ASCENDING)])

            print("Database connected successfully.")

            self.apply_expiry_discounts()
            self.show_expiry_warnings()

        except Exception as e:
            print(f"Database connection error: {e}")

    def apply_expiry_discounts(self):
        """Apply discount to items expiring within 30 days"""
        today = datetime.today()
        threshold = today + timedelta(days=30)

        soon_expiring_items = []

        for item in self.collection.find():
            try:
                expiry_date = datetime.strptime(item["expiry_date"], "%d-%m-%Y")

                if expiry_date <= threshold:
                    soon_expiring_items.append(item)

            except ValueError:
                print(f"Invalid expiry date for item: {item.get('item_name', 'Unknown')}")

        if not soon_expiring_items:
            return

        response = messagebox.askyesno(
            "Apply Discount?",
            "Some items are expiring soon. Apply a 10% discount?"
        )

        if response:
            for item in soon_expiring_items:
                discount = 0.1
                new_price = item["selling_price"] * (1 - discount)

                self.collection.update_one(
                    {"_id": item["_id"]},
                    {"$set": {"discounted_price": round(new_price, 2)}}
                )

                print(f"Discount applied to {item['item_name']} (₹{new_price:.2f})")

    def add_item(self, item_data, add_to_existing_batch):
        """Add new item or update existing batch"""
        barcode = item_data["barcode"]
        existing_batches = list(self.collection.find({"barcode": barcode}))

        if add_to_existing_batch and existing_batches:
            existing_batches.sort(key=lambda x: x["expiry_date"])
            oldest_batch = existing_batches[0]

            new_quantity = int(oldest_batch["quantity"]) + int(item_data["quantity"])

            self.collection.update_one(
                {"_id": oldest_batch["_id"]},
                {"$set": {"quantity": new_quantity}}
            )

            self.log_transaction(barcode, "add", item_data["quantity"], "Updated existing batch")

            print(f"Stock updated: {item_data['item_name']} → {new_quantity}")
            return

        # Validate required fields
        if "cost_price" not in item_data or "selling_price" not in item_data:
            print("Error: Missing price details.")
            return

        item_data["quantity"] = int(item_data["quantity"])
        item_data["cost_price"] = float(item_data["cost_price"])
        item_data["selling_price"] = float(item_data["selling_price"])

        expiry_date = datetime.strptime(item_data["expiry_date"], "%d-%m-%Y")
        today = datetime.today()
        threshold = today + timedelta(days=30)

        # Apply discount if near expiry
        if expiry_date <= threshold:
            discount = 0.1
            discounted_price = round(item_data["selling_price"] * (1 - discount), 2)
            item_data["discounted_price"] = discounted_price

            print(f"Discount auto-applied to {item_data['item_name']} (₹{discounted_price})")

        self.collection.insert_one(item_data)
        self.log_transaction(barcode, "add", item_data["quantity"], "New batch added")

        print(f"{item_data['item_name']} added successfully.")

    def remove_item(self, barcode, quantity):
        """Remove items and calculate profit"""
        barcode = str(barcode)
        quantity = int(quantity)

        batches = list(self.collection.find({"barcode": barcode}).sort("expiry_date", 1))

        if not batches:
            print("Item not found in inventory.")
            return 0

        total_profit = 0
        remaining_quantity = quantity

        for batch in batches:
            if remaining_quantity <= 0:
                break

            batch_quantity = int(batch["quantity"])
            cost_price = float(batch["cost_price"])
            selling_price = float(batch.get("discounted_price", batch["selling_price"]))

            profit_per_unit = selling_price - cost_price

            if batch_quantity <= remaining_quantity:
                total_profit += batch_quantity * profit_per_unit
                remaining_quantity -= batch_quantity

                self.collection.update_one(
                    {"_id": batch["_id"]},
                    {"$set": {"quantity": 0, "status": "sold_out"}}
                )

                self.log_transaction(barcode, "remove", batch_quantity, "Batch fully sold")

            else:
                total_profit += remaining_quantity * profit_per_unit
                new_quantity = batch_quantity - remaining_quantity

                self.collection.update_one(
                    {"_id": batch["_id"]},
                    {"$set": {"quantity": new_quantity}}
                )

                self.log_transaction(barcode, "remove", remaining_quantity, "Partial sale")

                remaining_quantity = 0

        if remaining_quantity > 0:
            print(f"Insufficient stock. {remaining_quantity} units not sold.")

        return round(total_profit, 2)

    def log_transaction(self, barcode, action, quantity, details=""):
        """Log inventory transactions"""
        log_entry = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "barcode": barcode,
            "action": action,
            "quantity": quantity,
            "details": details
        }
        self.transactions.insert_one(log_entry)

    def list_items(self):
        """Display all inventory items"""
        items = list(self.collection.find().sort("expiry_date", 1))

        if not items:
            print("Inventory is empty.")
            return

        for item in items:
            total_sold = sum(
                int(t["quantity"])
                for t in self.transactions.find({"barcode": item["barcode"], "action": "remove"})
            )

            print(f"{item['item_name']} | Stock: {item['quantity']} | Sold: {total_sold}")

    def show_expiry_warnings(self):
        """Show warning for items expiring within 7 days"""
        today = datetime.today()
        threshold = today + timedelta(days=7)

        soon_expiring_items = []

        for item in self.collection.find():
            try:
                expiry_date = datetime.strptime(item["expiry_date"], "%d-%m-%Y")

                if expiry_date <= threshold:
                    soon_expiring_items.append(item)

            except ValueError:
                print(f"Invalid date format for item: {item.get('item_name', 'Unknown')}")

        if soon_expiring_items:
            warning_message = "⚠ Items expiring soon:\n"

            for item in soon_expiring_items:
                warning_message += f"- {item['item_name']} (Expiry: {item['expiry_date']})\n"

            messagebox.showwarning("Expiry Warning", warning_message)