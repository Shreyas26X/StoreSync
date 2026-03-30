from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton, QLabel, QMessageBox,
    QLineEdit, QDialog, QFormLayout, QDialogButtonBox, QTableWidget,
    QTableWidgetItem, QHeaderView
)
from database import Database
from barcode import scan_barcode
import sys


class InputDialog(QDialog):
    """Reusable input dialog"""

    def __init__(self, prompt, is_int=False, is_float=False):
        super().__init__()
        self.setWindowTitle("Input")
        self.value = None

        layout = QFormLayout(self)
        self.input_field = QLineEdit(self)
        layout.addRow(prompt, self.input_field)

        buttons = QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        self.button_box = QDialogButtonBox(buttons)
        self.button_box.accepted.connect(self.handle_accept)
        self.button_box.rejected.connect(self.reject)
        layout.addWidget(self.button_box)

        self.is_int = is_int
        self.is_float = is_float

    def handle_accept(self):
        try:
            value = self.input_field.text().strip()

            if not value:
                raise ValueError("Empty input")

            if self.is_int:
                value = int(value)
            elif self.is_float:
                value = float(value)

            self.value = value
            self.accept()

        except ValueError:
            QMessageBox.critical(self, "Error", "Invalid input")


class InventoryGUI(QWidget):
    """PyQt GUI for Inventory System"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Inventory Management System")
        self.setGeometry(100, 100, 600, 400)

        self.db = Database()

        layout = QVBoxLayout()

        layout.addWidget(QLabel("Inventory Management System"))

        self.create_button(layout, "Scan & Add Item", self.scan_and_add)
        self.create_button(layout, "Scan & Remove Item", self.scan_and_remove)
        self.create_button(layout, "View Inventory", self.list_items)
        self.create_button(layout, "Exit", self.close)

        self.setLayout(layout)

    def create_button(self, layout, text, handler):
        btn = QPushButton(text)
        btn.clicked.connect(handler)
        layout.addWidget(btn)

    def get_input(self, prompt, is_int=False, is_float=False):
        dialog = InputDialog(prompt, is_int, is_float)
        if dialog.exec_():
            return dialog.value
        return None

    def scan_and_add(self):
        barcode_data = scan_barcode()

        if not barcode_data:
            QMessageBox.critical(self, "Error", "No barcode detected!")
            return

        existing_batches = list(self.db.collection.find({"barcode": barcode_data}))

        if existing_batches:
            item_name = existing_batches[0]["item_name"]

            response = QMessageBox.question(
                self, "Batch Found",
                f"{item_name} exists.\nAdd to existing batch?",
                QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel
            )

            if response == QMessageBox.Cancel:
                return

            if response == QMessageBox.Yes:
                quantity = self.get_input("Enter quantity:", is_int=True)
                if quantity is None:
                    return

                self.db.add_item({
                    "barcode": barcode_data,
                    "item_name": item_name,
                    "quantity": quantity
                }, True)
                return

        # New item input
        item_name = self.get_input("Enter item name:")
        manufacture_date = self.get_input("Enter Manufacture Date (DD-MM-YYYY):")
        expiry_date = self.get_input("Enter Expiry Date (DD-MM-YYYY):")
        quantity = self.get_input("Enter quantity:", is_int=True)
        cost_price = self.get_input("Enter cost price:", is_float=True)
        selling_price = self.get_input("Enter selling price:", is_float=True)

        if None in [item_name, manufacture_date, expiry_date, quantity, cost_price, selling_price]:
            return

        self.db.add_item({
            "barcode": barcode_data,
            "item_name": item_name,
            "quantity": quantity,
            "cost_price": cost_price,
            "selling_price": selling_price,
            "manufacture_date": manufacture_date,
            "expiry_date": expiry_date
        }, False)

    def scan_and_remove(self):
        barcode_data = scan_barcode()

        if not barcode_data:
            QMessageBox.critical(self, "Error", "No barcode detected!")
            return

        quantity = self.get_input("Enter quantity:", is_int=True)
        if quantity is None:
            return

        profit = self.db.remove_item(barcode_data, quantity)
        QMessageBox.information(self, "Profit", f"Total Profit: ₹{profit:.2f}")

    def list_items(self):
        items = list(self.db.collection.find().sort("expiry_date", 1))

        if not items:
            QMessageBox.information(self, "Inventory", "No items found.")
            return

        table = QTableWidget()
        table.setColumnCount(3)
        table.setHorizontalHeaderLabels(["Item", "Stock", "Expiry"])
        table.setRowCount(len(items))

        for row, item in enumerate(items):
            table.setItem(row, 0, QTableWidgetItem(item.get("item_name")))
            table.setItem(row, 1, QTableWidgetItem(str(item.get("quantity"))))
            table.setItem(row, 2, QTableWidgetItem(item.get("expiry_date")))

        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        dialog = QDialog(self)
        dialog.setWindowTitle("Inventory")
        layout = QVBoxLayout()
        layout.addWidget(table)
        dialog.setLayout(layout)
        dialog.exec_()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = InventoryGUI()
    window.show()
    sys.exit(app.exec_())