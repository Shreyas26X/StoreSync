from datetime import datetime


class InventoryItem:
    """Represents a single inventory item"""

    def __init__(self, item_name, quantity, cost_price, selling_price, manufacture_date, expiry_date):
        self.item_name = item_name
        self.quantity = int(quantity)
        self.cost_price = float(cost_price)
        self.selling_price = float(selling_price)

        self.manufacture_date = datetime.strptime(manufacture_date, "%d-%m-%Y")
        self.expiry_date = datetime.strptime(expiry_date, "%d-%m-%Y")

    def get_item_name(self):
        return self.item_name

    def get_quantity(self):
        return self.quantity

    def get_cost_price(self):
        return self.cost_price

    def get_selling_price(self):
        return self.selling_price

    def calculate_profit(self, sold_quantity):
        """Calculate profit for given sold quantity"""
        return (self.selling_price - self.cost_price) * sold_quantity

    def is_expired(self):
        """Check if item is expired"""
        return datetime.today() > self.expiry_date

    def __str__(self):
        return (
            f"Item: {self.item_name} | Qty: {self.quantity} | "
            f"Cost: ₹{self.cost_price:.2f} | Sell: ₹{self.selling_price:.2f} | "
            f"Expiry: {self.expiry_date.strftime('%d-%m-%Y')}"
        )