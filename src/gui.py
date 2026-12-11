"""StoreSync desktop app (Tkinter)."""
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from barcode import scan_barcode
from inventory import (
    DISCOUNT_RATE, DISCOUNT_WINDOW_DAYS, WARNING_WINDOW_DAYS,
    Inventory, InventoryError, format_date, parse_date,
)

BG = "#ecf0f1"
FONT = ("Segoe UI", 10)
ROW_COLORS = {"EXPIRED": "#f5b7b1", "Expiring soon": "#fad7a0", "Discounted": "#fcf3cf"}


class StoreSyncApp:
    def __init__(self, root, inventory=None):
        self.root = root
        self.inv = inventory or Inventory()
        root.title("StoreSync")
        root.configure(bg=BG)
        self.center(root, 520, 560)

        tk.Label(root, text="📦", font=("Segoe UI", 40), bg=BG).pack(pady=(15, 0))
        tk.Label(root, text="StoreSync", font=("Segoe UI", 18, "bold"), fg="#2c3e50", bg=BG).pack()
        tk.Label(root, text="Smart Inventory Management System", font=FONT,
                 fg="#7f8c8d", bg=BG).pack(pady=(0, 8))

        self.summary_label = tk.Label(root, font=FONT, fg="#2c3e50", bg=BG, justify="center")
        self.summary_label.pack(pady=(0, 10))

        style = {"width": 28, "height": 2, "font": FONT, "bg": "#3498db", "fg": "white",
                 "bd": 0, "activebackground": "#2980b9", "activeforeground": "white"}
        for text, command in [
            ("Scan & Add Item", self.add_item),
            ("Scan & Sell Item", self.sell_item),
            ("View Inventory", self.show_inventory),
            ("View Transactions", self.show_transactions),
        ]:
            tk.Button(root, text=text, command=command, **style).pack(pady=4)
        tk.Button(root, text="Exit", command=root.destroy, width=28, height=2, font=FONT,
                  bg="#e74c3c", fg="white", bd=0).pack(pady=(12, 0))

        self.refresh_summary()
        root.after(300, self.show_startup_warnings)

    # ------------------------------------------------------------ helpers
    @staticmethod
    def center(window, width, height):
        window.update_idletasks()
        x = (window.winfo_screenwidth() - width) // 2
        y = (window.winfo_screenheight() - height) // 2
        window.geometry(f"{width}x{height}+{x}+{y}")

    def refresh_summary(self):
        s = self.inv.summary()
        self.summary_label.config(
            text=f"{s['units_in_stock']} units in stock   |   Stock value: ₹{s['stock_value_at_cost']:,.2f}"
                 f"   |   Total profit: ₹{s['total_profit']:,.2f}"
        )

    def show_startup_warnings(self):
        expired = self.inv.expired()
        soon = self.inv.expiring_soon()
        if not expired and not soon:
            return
        lines = []
        if expired:
            lines.append("EXPIRED (cannot be sold):")
            lines += [f"  - {b.item_name}: {b.quantity} unit(s), expired {format_date(b.expiry_date)}" for b in expired]
        if soon:
            if lines:
                lines.append("")
            lines.append(f"Expiring within {WARNING_WINDOW_DAYS} days:")
            lines += [f"  - {b.item_name}: {b.quantity} unit(s), expires {format_date(b.expiry_date)}" for b in soon]
        messagebox.showwarning("Expiry warning", "\n".join(lines))

    def get_barcode(self):
        """Scan with the camera; if that fails, let the user type the barcode."""
        code = scan_barcode()
        if code:
            return code
        typed = simpledialog.askstring(
            "Barcode",
            "No barcode was scanned (no camera, or cancelled).\nType the barcode number instead:",
            parent=self.root,
        )
        return typed.strip() if typed and typed.strip() else None

    # ------------------------------------------------------------ add stock
    def add_item(self):
        barcode = self.get_barcode()
        if not barcode:
            return
        AddStockDialog(self.root, self.inv, barcode, on_done=self.refresh_summary)

    # ------------------------------------------------------------ sell stock
    def sell_item(self):
        barcode = self.get_barcode()
        if not barcode:
            return
        quantity = simpledialog.askinteger(
            "Sell item", f"Barcode {barcode}\nQuantity to sell:", parent=self.root, minvalue=1
        )
        if quantity is None:
            return
        try:
            sale = self.inv.remove_stock(barcode, quantity)
        except InventoryError as err:
            messagebox.showerror("Cannot sell", str(err))
            return
        self.refresh_summary()
        messagebox.showinfo(
            "Sale complete",
            f"{sale.quantity} x {sale.item_name}\nRevenue: ₹{sale.revenue:,.2f}\nProfit: ₹{sale.profit:,.2f}",
        )

    # ------------------------------------------------------------ tables
    def make_window(self, title, columns, widths, size=(900, 450)):
        window = tk.Toplevel(self.root)
        window.title(title)
        self.center(window, *size)
        frame = tk.Frame(window)
        frame.pack(expand=True, fill="both")
        tree = ttk.Treeview(frame, columns=columns, show="headings")
        for column, width in zip(columns, widths):
            tree.heading(column, text=column)
            tree.column(column, width=width, anchor="center")
        scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        tree.pack(expand=True, fill="both")
        return window, tree

    def show_inventory(self):
        batches = self.inv.list_batches()
        if not batches:
            messagebox.showinfo("Inventory", "No items in stock yet.")
            return
        window, tree = self.make_window(
            "Inventory",
            ("Barcode", "Item", "Stock", "Cost", "Price", "Expiry", "Status"),
            (110, 200, 70, 80, 80, 100, 110),
        )
        for tag, color in ROW_COLORS.items():
            tree.tag_configure(tag, background=color)
        for b in batches:
            price = f"₹{b.price:.2f}" + ("*" if b.price != b.selling_price else "")
            tree.insert("", "end", tags=(b.status,), values=(
                b.barcode, b.item_name, b.quantity, f"₹{b.cost_price:.2f}", price,
                format_date(b.expiry_date), b.status,
            ))
        tk.Label(window, bg=BG, fg="#555", anchor="w",
                 text=f"* {int(DISCOUNT_RATE * 100)}% discount applied automatically when expiry is within "
                      f"{DISCOUNT_WINDOW_DAYS} days.   Red = expired (cannot be sold), orange = expiring soon, yellow = discounted."
                 ).pack(fill="x")

    def show_transactions(self):
        rows = self.inv.transactions()
        if not rows:
            messagebox.showinfo("Transactions", "No transactions yet.")
            return
        window, tree = self.make_window(
            "Transactions",
            ("Time", "Item", "Action", "Qty", "Unit price", "Profit", "Details"),
            (155, 160, 60, 50, 80, 80, 270),
        )
        for t in rows:
            tree.insert("", "end", values=(
                t["timestamp"], t["item_name"], t["action"], t["quantity"],
                f"₹{t['unit_price']:.2f}", f"₹{t['profit']:.2f}" if t["action"] == "sale" else "-",
                t["details"],
            ))


class AddStockDialog(tk.Toplevel):
    """One form for adding stock; pre-filled when the barcode is already known."""

    def __init__(self, parent, inventory, barcode, on_done):
        super().__init__(parent)
        self.inv, self.barcode, self.on_done = inventory, barcode, on_done
        self.title("Add stock")
        self.configure(bg=BG, padx=20, pady=15)
        self.resizable(False, False)
        self.transient(parent)

        known = inventory.find_item(barcode)
        tk.Label(self, text=f"Barcode: {barcode}", font=("Segoe UI", 11, "bold"), bg=BG).grid(
            row=0, column=0, columnspan=2, pady=(0, 4), sticky="w")
        if known:
            tk.Label(self, text="Known item - details pre-filled. Use the same expiry date to add\n"
                                "to an existing batch, or a new one to start a new batch.",
                     bg=BG, fg="#555", justify="left").grid(row=1, column=0, columnspan=2, sticky="w")

        self.fields = {}
        spec = [
            ("name", "Item name", known.item_name if known else ""),
            ("qty", "Quantity", ""),
            ("cost", "Cost price (₹)", known.cost_price if known else ""),
            ("sell", "Selling price (₹)", known.selling_price if known else ""),
            ("mfg", "Manufacture date (DD-MM-YYYY)", ""),
            ("exp", "Expiry date (DD-MM-YYYY)", ""),
        ]
        for i, (key, label, initial) in enumerate(spec, start=2):
            tk.Label(self, text=label, bg=BG, font=FONT).grid(row=i, column=0, sticky="w", pady=3)
            entry = tk.Entry(self, width=24, font=FONT)
            entry.insert(0, str(initial))
            entry.grid(row=i, column=1, pady=3, padx=(10, 0))
            self.fields[key] = entry

        buttons = tk.Frame(self, bg=BG)
        buttons.grid(row=len(spec) + 2, column=0, columnspan=2, pady=(12, 0))
        tk.Button(buttons, text="Save", width=10, bg="#27ae60", fg="white", bd=0,
                  command=self.save).pack(side="left", padx=5)
        tk.Button(buttons, text="Cancel", width=10, command=self.destroy).pack(side="left", padx=5)

        self.fields["name" if not known else "qty"].focus_set()
        self.grab_set()
        parent.update_idletasks()

    def save(self):
        values = {key: entry.get().strip() for key, entry in self.fields.items()}
        try:
            _, created = self.inv.add_stock(
                self.barcode, values["name"], int(values["qty"]), float(values["cost"]),
                float(values["sell"]), parse_date(values["mfg"]), parse_date(values["exp"]),
            )
        except ValueError as err:
            text = str(err)
            if text.startswith("invalid literal"):
                text = "Quantity must be a whole number and prices must be numbers."
            elif text.startswith("could not convert"):
                text = "Prices must be numbers."
            messagebox.showerror("Please check the form", text, parent=self)
            return
        except InventoryError as err:
            messagebox.showerror("Error", str(err), parent=self)
            return
        self.on_done()
        messagebox.showinfo("Saved", "New batch created." if created else "Added to the existing batch.",
                            parent=self)
        self.destroy()


def main():
    root = tk.Tk()
    StoreSyncApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
