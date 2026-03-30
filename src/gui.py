import tkinter as tk
from tkinter import messagebox, ttk
from database import Database
from barcode import scan_barcode


class InventoryGUI:
    """GUI for Inventory Management System"""

    def __init__(self, root):
        self.root = root
        self.root.title("StoreSync")
        self.center_window(self.root, 600, 450)

        # Background color
        self.root.configure(bg="#ecf0f1")

        self.db = Database()
	
        #logo
        logo = tk.Label(
                root,
                text="📦",
                font=("Segoe UI", 40),
                bg="#ecf0f1"
        )
        logo.pack(pady=5)

        # Title
        title = tk.Label(
            root,
            text="StoreSync",
            font=("Segoe UI", 18, "bold"),
            fg="#2c3e50",
            bg="#ecf0f1"
        )
        title.pack(pady=10)

        # Subtitle
        subtitle = tk.Label(
            root,
            text="Smart Inventory Management System",
            font=("Segoe UI", 10),
            bg="#ecf0f1",
            fg="#7f8c8d"
        )
        subtitle.pack(pady=5)

        self.create_buttons()

    def create_buttons(self):
        btn_style = {
            "width": 25,
            "height": 2,
            "font": ("Segoe UI", 10),
            "bg": "#3498db",
            "fg": "white",
            "bd": 0,
            "activebackground": "#2980b9"
        }

        tk.Button(self.root, text="Scan & Add Item", command=self.scan_and_add, **btn_style).pack(pady=5)
        tk.Button(self.root, text="Scan & Remove Item", command=self.scan_and_remove, **btn_style).pack(pady=5)
        tk.Button(self.root, text="View Inventory", command=self.list_items, **btn_style).pack(pady=5)
        tk.Button(self.root, text="View Transactions", command=self.view_transactions, **btn_style).pack(pady=5)

        tk.Button(
            self.root,
            text="Exit",
            command=self.root.quit,
            width=25,
            height=2,
            font=("Segoe UI", 10),
            bg="#e74c3c",
            fg="white",
            bd=0
        ).pack(pady=10)

    def center_window(self, window, width=300, height=150):
        window.update_idletasks()
        x = (window.winfo_screenwidth() // 2) - (width // 2)
        y = (window.winfo_screenheight() // 2) - (height // 2)
        window.geometry(f"{width}x{height}+{x}+{y}")

    def get_user_input(self, prompt, is_int=False, is_float=False):
        input_window = tk.Toplevel(self.root)
        input_window.title("Input")
        self.center_window(input_window, 300, 150)

        tk.Label(input_window, text=prompt).pack(pady=5)
        entry = tk.Entry(input_window)
        entry.pack(pady=5)

        result = tk.StringVar()

        def submit():
            value = entry.get().strip()

            if not value:
                messagebox.showerror("Error", "Input cannot be empty.")
                return

            try:
                if is_int:
                    value = int(value)
                elif is_float:
                    value = float(value)

                result.set(value)
                input_window.destroy()

            except ValueError:
                messagebox.showerror("Error", "Invalid input.")

        tk.Button(input_window, text="Submit", command=submit).pack(pady=10)

        input_window.wait_window()
        return result.get() if result.get() else None

    def scan_and_add(self):
        barcode_data = scan_barcode()

        if not barcode_data:
            messagebox.showerror("Error", "No barcode detected!")
            return

        existing_batches = list(self.db.collection.find({"barcode": barcode_data}))

        if existing_batches:
            item_name = existing_batches[0]["item_name"]

            response = messagebox.askyesnocancel(
                "Batch Found",
                f"{item_name} exists.\nYes: Add to existing\nNo: Create new batch"
            )

            if response is None:
                return

            if response:
                quantity = self.get_user_input("Enter quantity:", is_int=True)
                if quantity is None:
                    return

                self.db.add_item({
                    "barcode": barcode_data,
                    "item_name": item_name,
                    "quantity": quantity
                }, True)
                return

        item_name = self.get_user_input("Enter item name:")
        manufacture_date = self.get_user_input("Enter Manufacture Date (DD-MM-YYYY):")
        expiry_date = self.get_user_input("Enter Expiry Date (DD-MM-YYYY):")

        quantity = self.get_user_input("Enter quantity:", is_int=True)
        cost_price = self.get_user_input("Enter cost price:", is_float=True)
        selling_price = self.get_user_input("Enter selling price:", is_float=True)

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
            messagebox.showerror("Error", "No barcode detected!")
            return

        quantity = self.get_user_input("Enter quantity:", is_int=True)
        if quantity is None:
            return

        profit = self.db.remove_item(barcode_data, quantity)
        messagebox.showinfo("Profit", f"Total Profit: ₹{profit:.2f}")

    def list_items(self):
        items = list(self.db.collection.find())

        if not items:
            messagebox.showinfo("Inventory", "No items available.")
            return

        window = tk.Toplevel(self.root)
        window.title("Inventory")
        self.center_window(window, 800, 400)

        tree = ttk.Treeview(window, columns=("Item", "Stock", "Expiry"), show="headings")
        tree.heading("Item", text="Item Name")
        tree.heading("Stock", text="Stock")
        tree.heading("Expiry", text="Expiry Date")

        for item in items:
            tree.insert("", "end", values=(
                item.get("item_name"),
                item.get("quantity"),
                item.get("expiry_date")
            ))

        tree.pack(expand=True, fill="both")

    def view_transactions(self):
        transactions = list(self.db.transactions.find())

        if not transactions:
            messagebox.showinfo("Transactions", "No records found.")
            return

        window = tk.Toplevel(self.root)
        window.title("Transactions")
        self.center_window(window, 800, 400)

        tree = ttk.Treeview(window, columns=("Time", "Action", "Qty"), show="headings")
        tree.heading("Time", text="Timestamp")
        tree.heading("Action", text="Action")
        tree.heading("Qty", text="Quantity")

        for t in transactions:
            tree.insert("", "end", values=(
                t.get("timestamp"),
                t.get("action"),
                t.get("quantity")
            ))

        tree.pack(expand=True, fill="both")


if __name__ == "__main__":
    root = tk.Tk()
    app = InventoryGUI(root)
    root.mainloop()