"""Core inventory logic for StoreSync.

This module has no GUI or camera code, so it can be tested on its own.
Data is stored in a local SQLite file (no database server to install).
"""
import os
import sqlite3
from dataclasses import dataclass
from datetime import date, datetime, timedelta

DATE_FORMAT = "%d-%m-%Y"      # how dates are typed and shown (DD-MM-YYYY)
DISCOUNT_RATE = 0.10           # 10% off ...
DISCOUNT_WINDOW_DAYS = 30      # ... for stock expiring within 30 days
WARNING_WINDOW_DAYS = 7        # "expiring soon" warning window


# ---------------------------------------------------------------- errors
class InventoryError(Exception):
    """Base class for all inventory errors (messages are safe to show users)."""


class ItemNotFound(InventoryError):
    pass


class InsufficientStock(InventoryError):
    def __init__(self, requested, available, expired=0):
        self.requested = requested
        self.available = available
        self.expired = expired
        message = f"Only {available} unit(s) available to sell, but {requested} requested."
        if expired:
            message += f" {expired} unit(s) are expired and cannot be sold."
        super().__init__(message)


# ---------------------------------------------------------------- helpers
def parse_date(text):
    """Turn 'DD-MM-YYYY' into a date, with a friendly error message."""
    try:
        return datetime.strptime(str(text).strip(), DATE_FORMAT).date()
    except ValueError:
        raise ValueError(f"'{text}' is not a valid date. Use DD-MM-YYYY, e.g. 25-12-2026.")


def format_date(value):
    return value.strftime(DATE_FORMAT)


def effective_price(selling_price, expiry, today):
    """Selling price, reduced by the discount when expiry is close."""
    days_left = (expiry - today).days
    if 0 <= days_left <= DISCOUNT_WINDOW_DAYS:
        return round(selling_price * (1 - DISCOUNT_RATE), 2)
    return round(selling_price, 2)


def default_db_path():
    folder = os.path.join(os.path.expanduser("~"), "StoreSync")
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, "storesync.db")


# ---------------------------------------------------------------- data classes
@dataclass
class Batch:
    id: int
    barcode: str
    item_name: str
    quantity: int
    cost_price: float
    selling_price: float
    manufacture_date: date
    expiry_date: date
    price: float          # price actually charged today (after any discount)
    days_left: int

    @property
    def status(self):
        if self.quantity <= 0:
            return "Sold out"
        if self.days_left < 0:
            return "EXPIRED"
        if self.days_left <= WARNING_WINDOW_DAYS:
            return "Expiring soon"
        if self.days_left <= DISCOUNT_WINDOW_DAYS:
            return "Discounted"
        return "OK"


@dataclass
class SaleResult:
    barcode: str
    item_name: str
    quantity: int
    revenue: float
    profit: float
    batches_used: int


# ---------------------------------------------------------------- main class
class Inventory:
    def __init__(self, path=None, today=None):
        """path: SQLite file (':memory:' for tests). today: function returning a date."""
        self._today = today or date.today
        self.conn = sqlite3.connect(path or default_db_path())
        self.conn.row_factory = sqlite3.Row
        self._create_tables()

    def close(self):
        self.conn.close()

    def today(self):
        return self._today()

    def _create_tables(self):
        with self.conn:
            self.conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS batches (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    barcode TEXT NOT NULL,
                    item_name TEXT NOT NULL,
                    quantity INTEGER NOT NULL CHECK (quantity >= 0),
                    cost_price REAL NOT NULL,
                    selling_price REAL NOT NULL,
                    manufacture_date TEXT NOT NULL,   -- stored as YYYY-MM-DD so it sorts correctly
                    expiry_date TEXT NOT NULL         -- stored as YYYY-MM-DD so it sorts correctly
                );
                CREATE INDEX IF NOT EXISTS idx_batches_barcode ON batches (barcode, expiry_date);
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    barcode TEXT NOT NULL,
                    item_name TEXT NOT NULL,
                    action TEXT NOT NULL,             -- 'add' or 'sale'
                    quantity INTEGER NOT NULL,
                    unit_price REAL NOT NULL,
                    profit REAL NOT NULL DEFAULT 0,
                    details TEXT NOT NULL DEFAULT ''
                );
                """
            )

    def _to_batch(self, row):
        expiry = date.fromisoformat(row["expiry_date"])
        today = self.today()
        return Batch(
            id=row["id"],
            barcode=row["barcode"],
            item_name=row["item_name"],
            quantity=row["quantity"],
            cost_price=row["cost_price"],
            selling_price=row["selling_price"],
            manufacture_date=date.fromisoformat(row["manufacture_date"]),
            expiry_date=expiry,
            price=effective_price(row["selling_price"], expiry, today),
            days_left=(expiry - today).days,
        )

    def _log(self, barcode, item_name, action, quantity, unit_price, profit=0.0, details=""):
        self.conn.execute(
            "INSERT INTO transactions (timestamp, barcode, item_name, action, quantity, unit_price, profit, details)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), barcode, item_name, action,
             quantity, unit_price, round(profit, 2), details),
        )

    # ------------------------------------------------------------ adding stock
    def add_stock(self, barcode, item_name, quantity, cost_price, selling_price,
                  manufacture_date, expiry_date):
        """Add stock. If a batch with the same barcode and expiry date already exists,
        the quantity is added to it (cost price becomes the weighted average).
        Returns (batch_id, created_new_batch)."""
        barcode = str(barcode).strip()
        item_name = str(item_name).strip()
        if not barcode:
            raise ValueError("Barcode is required.")
        if not item_name:
            raise ValueError("Item name is required.")
        quantity = int(quantity)
        cost_price = float(cost_price)
        selling_price = float(selling_price)
        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero.")
        if cost_price < 0 or selling_price < 0:
            raise ValueError("Prices cannot be negative.")
        if expiry_date < manufacture_date:
            raise ValueError("Expiry date cannot be before the manufacture date.")

        with self.conn:
            existing = self.conn.execute(
                "SELECT * FROM batches WHERE barcode = ? AND expiry_date = ?",
                (barcode, expiry_date.isoformat()),
            ).fetchone()

            if existing:
                old_qty = existing["quantity"]
                new_qty = old_qty + quantity
                avg_cost = (old_qty * existing["cost_price"] + quantity * cost_price) / new_qty
                self.conn.execute(
                    "UPDATE batches SET quantity = ?, cost_price = ?, selling_price = ?, item_name = ? WHERE id = ?",
                    (new_qty, round(avg_cost, 4), selling_price, item_name, existing["id"]),
                )
                batch_id, created = existing["id"], False
                details = "Added to existing batch"
            else:
                cursor = self.conn.execute(
                    "INSERT INTO batches (barcode, item_name, quantity, cost_price, selling_price,"
                    " manufacture_date, expiry_date) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (barcode, item_name, quantity, cost_price, selling_price,
                     manufacture_date.isoformat(), expiry_date.isoformat()),
                )
                batch_id, created = cursor.lastrowid, True
                details = "New batch"

            self._log(barcode, item_name, "add", quantity, cost_price, 0.0,
                      f"{details} (expiry {format_date(expiry_date)})")
        return batch_id, created

    # ------------------------------------------------------------ selling stock
    def remove_stock(self, barcode, quantity):
        """Sell `quantity` units, taking from the batch that expires first (FEFO).
        Expired stock is never sold. The sale is all-or-nothing."""
        barcode = str(barcode).strip()
        quantity = int(quantity)
        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero.")

        today = self.today()
        with self.conn:
            rows = self.conn.execute(
                "SELECT * FROM batches WHERE barcode = ? ORDER BY expiry_date ASC, id ASC",
                (barcode,),
            ).fetchall()
            if not rows:
                raise ItemNotFound(f"No item with barcode {barcode} found in inventory.")

            batches = [self._to_batch(r) for r in rows if r["quantity"] > 0]
            sellable = [b for b in batches if b.days_left >= 0]
            expired_units = sum(b.quantity for b in batches if b.days_left < 0)
            available = sum(b.quantity for b in sellable)
            if available < quantity:
                raise InsufficientStock(quantity, available, expired_units)

            remaining = quantity
            revenue = profit = 0.0
            used = 0
            for batch in sellable:          # already ordered by earliest expiry
                if remaining == 0:
                    break
                take = min(batch.quantity, remaining)
                batch_profit = (batch.price - batch.cost_price) * take
                self.conn.execute(
                    "UPDATE batches SET quantity = quantity - ? WHERE id = ?", (take, batch.id)
                )
                self._log(barcode, batch.item_name, "sale", take, batch.price, batch_profit,
                          f"Batch expiring {format_date(batch.expiry_date)}")
                revenue += batch.price * take
                profit += batch_profit
                remaining -= take
                used += 1

        return SaleResult(barcode, sellable[0].item_name, quantity,
                          round(revenue, 2), round(profit, 2), used)

    # ------------------------------------------------------------ reading data
    def list_batches(self, include_empty=False):
        sql = "SELECT * FROM batches"
        if not include_empty:
            sql += " WHERE quantity > 0"
        sql += " ORDER BY expiry_date ASC, item_name ASC"
        return [self._to_batch(r) for r in self.conn.execute(sql).fetchall()]

    def find_item(self, barcode):
        """Most recently added batch for a barcode (used to pre-fill the add form)."""
        row = self.conn.execute(
            "SELECT * FROM batches WHERE barcode = ? ORDER BY id DESC LIMIT 1",
            (str(barcode).strip(),),
        ).fetchone()
        return self._to_batch(row) if row else None

    def expiring_soon(self, days=WARNING_WINDOW_DAYS):
        return [b for b in self.list_batches() if 0 <= b.days_left <= days]

    def expired(self):
        return [b for b in self.list_batches() if b.days_left < 0]

    def transactions(self):
        return self.conn.execute("SELECT * FROM transactions ORDER BY id DESC").fetchall()

    def summary(self):
        batches = self.list_batches()
        total_profit = self.conn.execute(
            "SELECT COALESCE(SUM(profit), 0) FROM transactions WHERE action = 'sale'"
        ).fetchone()[0]
        return {
            "units_in_stock": sum(b.quantity for b in batches),
            "stock_value_at_cost": round(sum(b.quantity * b.cost_price for b in batches), 2),
            "total_profit": round(total_profit, 2),
            "expired_units": sum(b.quantity for b in batches if b.days_left < 0),
        }
