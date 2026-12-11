import os
import sys
from datetime import date

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from inventory import (  # noqa: E402
    Inventory, InsufficientStock, ItemNotFound, effective_price, parse_date,
)

TODAY = date(2026, 12, 15)


@pytest.fixture
def inv():
    inventory = Inventory(":memory:", today=lambda: TODAY)
    yield inventory
    inventory.close()


def add(inv, barcode="111", name="Milk", qty=10, cost=20, sell=30, expiry=date(2027, 6, 1)):
    return inv.add_stock(barcode, name, qty, cost, sell, date(2026, 1, 1), expiry)


# ---- dates -----------------------------------------------------------------
def test_parse_date_accepts_dd_mm_yyyy():
    assert parse_date("05-01-2027") == date(2027, 1, 5)


@pytest.mark.parametrize("bad", ["2027-01-05", "32-01-2027", "abc", ""])
def test_parse_date_rejects_bad_input(bad):
    with pytest.raises(ValueError):
        parse_date(bad)


# ---- batch order (bug: dates were sorted as text) --------------------------
def test_earliest_expiry_sells_first_across_year_boundary(inv):
    # As text, "05-01-2027" sorts before "20-12-2026" -- the old code sold the wrong batch.
    add(inv, qty=5, expiry=date(2027, 1, 5))
    add(inv, qty=5, expiry=date(2026, 12, 20))
    inv.remove_stock("111", 5)
    remaining = {b.expiry_date: b.quantity for b in inv.list_batches()}
    assert remaining == {date(2027, 1, 5): 5}      # the December batch was sold


def test_sale_spans_multiple_batches_in_expiry_order(inv):
    add(inv, qty=3, cost=10, sell=20, expiry=date(2027, 3, 1))
    add(inv, qty=4, cost=10, sell=20, expiry=date(2027, 2, 1))
    result = inv.remove_stock("111", 5)
    assert result.batches_used == 2
    left = {b.expiry_date: b.quantity for b in inv.list_batches()}
    assert left == {date(2027, 3, 1): 2}


# ---- profit ----------------------------------------------------------------
def test_profit_is_price_minus_cost(inv):
    add(inv, qty=10, cost=20, sell=30)
    result = inv.remove_stock("111", 4)
    assert result.profit == 40.0 and result.revenue == 120.0


def test_discount_applies_within_30_days_and_changes_profit(inv):
    add(inv, qty=10, cost=20, sell=100, expiry=date(2026, 12, 25))    # 10 days left
    result = inv.remove_stock("111", 1)
    assert result.revenue == 90.0 and result.profit == 70.0


def test_effective_price_edges():
    assert effective_price(100, date(2026, 1, 16), date(2026, 1, 1)) == 90.0   # 15 days
    assert effective_price(100, date(2026, 1, 31), date(2026, 1, 1)) == 90.0   # exactly 30
    assert effective_price(100, date(2026, 2, 1), date(2026, 1, 1)) == 100.0   # 31 days


# ---- expired / missing / too much stock ------------------------------------
def test_expired_stock_is_never_sold(inv):
    add(inv, qty=5, expiry=date(2026, 12, 1))   # expired
    add(inv, qty=2, expiry=date(2027, 6, 1))
    with pytest.raises(InsufficientStock) as err:
        inv.remove_stock("111", 3)
    assert err.value.available == 2 and err.value.expired == 5


def test_item_expiring_today_can_still_be_sold(inv):
    add(inv, qty=1, expiry=TODAY)
    assert inv.remove_stock("111", 1).quantity == 1


def test_unknown_barcode_raises(inv):
    with pytest.raises(ItemNotFound):
        inv.remove_stock("999", 1)


def test_selling_too_much_changes_nothing(inv):
    add(inv, qty=3)
    with pytest.raises(InsufficientStock):
        inv.remove_stock("111", 10)
    assert inv.list_batches()[0].quantity == 3
    assert len(inv.transactions()) == 1             # only the original "add"


# ---- adding stock ----------------------------------------------------------
def test_same_barcode_and_expiry_merges_into_one_batch(inv):
    add(inv, qty=10, cost=20)
    batch_id, created = add(inv, qty=10, cost=30)
    assert created is False
    (batch,) = inv.list_batches()
    assert batch.quantity == 20 and batch.cost_price == 25.0     # weighted average


def test_different_expiry_creates_new_batch(inv):
    add(inv, expiry=date(2027, 1, 1))
    _, created = add(inv, expiry=date(2027, 2, 1))
    assert created is True and len(inv.list_batches()) == 2


@pytest.mark.parametrize("kwargs", [
    {"qty": 0}, {"qty": -5}, {"cost": -1}, {"sell": -1}, {"name": "  "},
])
def test_invalid_stock_is_rejected(inv, kwargs):
    with pytest.raises(ValueError):
        add(inv, **kwargs)


def test_expiry_before_manufacture_is_rejected(inv):
    with pytest.raises(ValueError):
        inv.add_stock("1", "X", 1, 1, 2, date(2027, 1, 1), date(2026, 1, 1))


# ---- reporting -------------------------------------------------------------
def test_transactions_record_profit_and_summary_totals(inv):
    add(inv, qty=10, cost=20, sell=30)
    inv.remove_stock("111", 2)
    sale = [t for t in inv.transactions() if t["action"] == "sale"][0]
    assert sale["profit"] == 20.0 and sale["unit_price"] == 30.0
    summary = inv.summary()
    assert summary["units_in_stock"] == 8 and summary["total_profit"] == 20.0


def test_status_labels(inv):
    add(inv, barcode="a", expiry=date(2026, 12, 1))     # expired
    add(inv, barcode="b", expiry=date(2026, 12, 18))    # 3 days
    add(inv, barcode="c", expiry=date(2027, 1, 5))      # 21 days
    add(inv, barcode="d", expiry=date(2027, 8, 1))
    status = {b.barcode: b.status for b in inv.list_batches()}
    assert status == {"a": "EXPIRED", "b": "Expiring soon", "c": "Discounted", "d": "OK"}


def test_data_survives_reopening_the_database(tmp_path):
    path = str(tmp_path / "store.db")
    first = Inventory(path, today=lambda: TODAY)
    add(first)
    first.close()
    second = Inventory(path, today=lambda: TODAY)
    assert second.list_batches()[0].quantity == 10
    second.close()
