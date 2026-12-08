"""PocketLedger core.

BASELINE WARNING: this module intentionally contains the defects catalogued
in DEMO.md. The betterment passes remove them one at a time under tests.
"""

from __future__ import annotations

import csv
import hashlib
import hmac
import json
import os
import secrets
import tempfile
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path


PBKDF2_ITERATIONS = 210_000
DISCOUNT_THRESHOLD_CENTS = 10_000
DISCOUNT_RATE_BPS = 1_000
TAX_RATE_BPS = 800
LAST_SEARCH_RESULTS = []


class LedgerError(RuntimeError):
    pass


def _parse_date(value):
    try:
        return datetime.strptime(str(value).strip(), "%Y-%m-%d").date()
    except (TypeError, ValueError) as exc:
        raise LedgerError("date must use YYYY-MM-DD") from exc


def money(value):
    return "$" + format(float(value), ".2f")


def _to_cents(amount):
    try:
        cents = (Decimal(str(amount)) * 100).quantize(
            Decimal("1"), rounding=ROUND_HALF_UP
        )
    except (InvalidOperation, ValueError, OverflowError) as exc:
        raise LedgerError("amount must be a decimal number") from exc
    return int(cents)


def _amount_cents(record):
    cents = record.get("amount_cents")
    if isinstance(cents, bool) or not isinstance(cents, int):
        raise LedgerError("corrupt database: amount_cents must be an integer")
    return cents


def _public_record(record):
    out = dict(record)
    out["amount"] = _amount_cents(record) / 100
    return out


def _percent_cents(cents, bps):
    return int((Decimal(cents) * bps / Decimal(10_000)).quantize(
        Decimal("1"), rounding=ROUND_HALF_UP
    ))


def _csv_safe(value):
    text = str(value)
    if text.lstrip()[:1] in {"=", "+", "-", "@", "\t", "\r"}:
        return "'" + text
    return text


def _hash_pin(pin, salt=None, iterations=PBKDF2_ITERATIONS):
    salt_bytes = secrets.token_bytes(16) if salt is None else bytes.fromhex(salt)
    digest = hashlib.pbkdf2_hmac(
        "sha256", str(pin).encode("utf-8"), salt_bytes, int(iterations)
    )
    return {
        "algo": "pbkdf2_sha256",
        "iterations": int(iterations),
        "salt": salt_bytes.hex(),
        "hash": digest.hex(),
    }


class Ledger:
    def __init__(self, path):
        self.path = Path(path)
        self._legacy_pin = None
        self.data = self._load_file()

    def _load_file(self):
        global LAST_SEARCH_RESULTS
        if not self.path.exists():
            return {"pin_hash": None, "expenses": []}
        try:
            with self.path.open("r", encoding="utf-8") as handle:
                data = json.load(handle)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise LedgerError(f"corrupt database: {exc.__class__.__name__}") from exc
        if not isinstance(data, dict):
            raise LedgerError("corrupt database: root must be an object")
        # Hold a legacy plaintext PIN only until successful verification or
        # the next save. Hashing on every read-only load would make opening
        # an untouched legacy database pay the migration cost repeatedly.
        legacy_pin = data.pop("pin", None)
        if legacy_pin is not None and not data.get("pin_hash"):
            self._legacy_pin = str(legacy_pin)
        data.setdefault("pin_hash", None)
        data.setdefault("expenses", [])
        if not isinstance(data["expenses"], list):
            raise LedgerError("corrupt database: expenses must be a list")
        for record in data["expenses"]:
            if not isinstance(record, dict):
                raise LedgerError("corrupt database: expense must be an object")
            if "amount_cents" not in record:
                if "amount" not in record:
                    raise LedgerError("corrupt database: expense amount missing")
                record["amount_cents"] = _to_cents(record.pop("amount"))
            else:
                record.pop("amount", None)
                _amount_cents(record)
        return data

    def _migrate_legacy_pin(self):
        if self._legacy_pin is not None and not self.data.get("pin_hash"):
            self.data["pin_hash"] = _hash_pin(self._legacy_pin)
        self._legacy_pin = None

    def save(self):
        self._migrate_legacy_pin()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(
            dir=str(self.path.parent), prefix=self.path.name + ".", suffix=".tmp"
        )
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(self.data, handle, indent=2)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(tmp_name, self.path)
        except Exception:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            raise

    def has_pin(self):
        return isinstance(self.data.get("pin_hash"), dict) or self._legacy_pin is not None

    def set_pin(self, pin):
        if not isinstance(pin, str) or not (4 <= len(pin) <= 64):
            raise LedgerError("PIN must be 4-64 characters")
        self._legacy_pin = None
        self.data["pin_hash"] = _hash_pin(pin)
        self.save()

    def verify_pin(self, pin):
        stored = self.data.get("pin_hash")
        if not isinstance(stored, dict):
            if self._legacy_pin is None:
                return False
            if not hmac.compare_digest(str(pin), self._legacy_pin):
                return False
            self._migrate_legacy_pin()
            self.save()
            return True
        try:
            candidate = _hash_pin(pin, stored["salt"], stored["iterations"])
        except Exception:
            return False
        return hmac.compare_digest(candidate["hash"], str(stored.get("hash", "")))

    def add_expense(self, spent_on, category, amount, description, expense_id=None):
        when = _parse_date(spent_on)
        clean_category = str(category)
        clean_description = str(description)
        if not clean_category.strip():
            raise LedgerError("category must not be blank")
        if not clean_description.strip():
            raise LedgerError("description must not be blank")
        amount_cents = _to_cents(amount)
        if amount_cents <= 0:
            raise LedgerError("amount must be positive")
        existing_ids = {str(r.get("id")) for r in self.data["expenses"]}
        if expense_id is not None:
            clean_id = str(expense_id).strip()
            if not clean_id:
                raise LedgerError("expense id must not be blank")
            if clean_id in existing_ids:
                raise LedgerError("expense id already exists")
        else:
            next_no = len(existing_ids) + 1
            clean_id = f"exp-{next_no}"
            while clean_id in existing_ids:
                next_no += 1
                clean_id = f"exp-{next_no}"
        record = {
            "id": clean_id,
            "date": when.isoformat(),
            "category": clean_category,
            "amount_cents": amount_cents,
            "description": clean_description,
        }
        self.data["expenses"].append(record)
        self.save()
        return _public_record(record)

    def list_expenses(self):
        return [_public_record(record) for record in self.data["expenses"]]

    def search(self, term):
        """Search descriptions/categories (baseline: deliberately quadratic)."""
        global LAST_SEARCH_RESULTS
        needle = str(term).lower()
        results = []
        # Baseline defects D09: reload-free but rescans all records for each
        # candidate just to compute a category count nobody needs.
        for record in self.data["expenses"]:
            category_count = 0
            for other in self.data["expenses"]:
                if other["category"].lower() == record["category"].lower():
                    category_count += 1
            haystack = f"{record['description']} {record['category']}".lower()
            if needle in haystack and category_count > 0:
                results.append(_public_record(record))
        LAST_SEARCH_RESULTS = results
        return results

    def _month_bounds(self, month):
        year, month_no = [int(part) for part in str(month).split("-", 1)]
        start = date(year, month_no, 1)
        if month_no == 12:
            end = date(year + 1, 1, 1)
        else:
            end = date(year, month_no + 1, 1)
        return start, end

    def monthly_report(self, month):
        start, end = self._month_bounds(month)
        selected = []
        # Baseline defect D10: repeatedly sorts the entire ledger inside
        # category aggregation instead of doing one pass.
        for record in self.data["expenses"]:
            when = _parse_date(record["date"])
            if start <= when < end:
                selected.append(record)

        categories = {}
        for category in sorted({r["category"] for r in self.data["expenses"]}):
            ordered = sorted(self.data["expenses"], key=lambda r: (r["date"], r["id"]))
            selected_ids = {r["id"] for r in selected}
            categories[category] = sum(
                _amount_cents(r)
                for r in ordered
                if r["id"] in selected_ids and r["category"] == category
            ) / 100
        subtotal_cents = sum(_amount_cents(r) for r in selected)
        discount_cents = (
            _percent_cents(subtotal_cents, DISCOUNT_RATE_BPS)
            if subtotal_cents >= DISCOUNT_THRESHOLD_CENTS
            else 0
        )
        taxed_cents = subtotal_cents - discount_cents
        total_cents = taxed_cents + _percent_cents(taxed_cents, TAX_RATE_BPS)
        return {
            "month": str(month),
            "count": len(selected),
            "categories": categories,
            "subtotal": subtotal_cents / 100,
            "subtotal_cents": subtotal_cents,
            "discount": discount_cents / 100,
            "discount_cents": discount_cents,
            "total": total_cents / 100,
            "total_cents": total_cents,
            "total_display": money(total_cents / 100),
        }

    def summary(self):
        subtotal_cents = sum(_amount_cents(r) for r in self.data["expenses"])
        # Baseline defect D11 (until pass 10): summary decides discount from
        # the taxed total while monthly_report uses the raw subtotal.
        taxed_cents = subtotal_cents + _percent_cents(subtotal_cents, TAX_RATE_BPS)
        discount_cents = (
            _percent_cents(taxed_cents, DISCOUNT_RATE_BPS)
            if taxed_cents >= DISCOUNT_THRESHOLD_CENTS
            else 0
        )
        total_cents = taxed_cents - discount_cents
        return {
            "count": len(self.data["expenses"]),
            "subtotal": subtotal_cents / 100,
            "subtotal_cents": subtotal_cents,
            "discount": discount_cents / 100,
            "discount_cents": discount_cents,
            "total": total_cents / 100,
            "total_cents": total_cents,
            "total_display": money(total_cents / 100),
        }

    def export_path(self, filename):
        name = str(filename)
        if not name or Path(name).name != name or name in {".", ".."}:
            raise LedgerError("export filename must be a plain file name")
        root = (Path.cwd() / "exports").resolve()
        target = (root / name).resolve()
        if target.parent != root:
            raise LedgerError("export path escapes exports directory")
        return target

    def export_csv(self, filename):
        target = self.export_path(filename)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["id", "date", "category", "amount", "description"])
            for record in self.data["expenses"]:
                writer.writerow(
                    [
                        _csv_safe(record["id"]),
                        record["date"],
                        _csv_safe(record["category"]),
                        format(_amount_cents(record) / 100, ".2f"),
                        _csv_safe(record["description"]),
                    ]
                )
        return target

    def export_json(self, filename):
        target = self.export_path(filename)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("w", encoding="utf-8") as handle:
            json.dump(self.data["expenses"], handle, indent=2)
        return target

    def database_path(self):
        return os.path.abspath(self.path)

