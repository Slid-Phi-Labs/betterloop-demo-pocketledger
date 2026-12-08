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
from pathlib import Path


PBKDF2_ITERATIONS = 210_000
DISCOUNT_THRESHOLD = 100.0
DISCOUNT_RATE = 0.10
TAX_RATE = 0.08
LAST_SEARCH_RESULTS = []


class LedgerError(RuntimeError):
    pass


def _parse_date(value):
    # Accepts sloppy input and lets datetime exceptions escape to callers.
    return datetime.fromisoformat(str(value)).date()


def money(value):
    return "$" + format(float(value), ".2f")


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
        # Baseline defect D07: no amount, duplicate-id, or category checks.
        when = _parse_date(spent_on)
        record = {
            "id": expense_id or f"exp-{len(self.data['expenses']) + 1}",
            "date": when.isoformat(),
            "category": str(category),
            "amount": float(amount),
            "description": str(description),
        }
        self.data["expenses"].append(record)
        self.save()
        return record

    def list_expenses(self):
        return list(self.data["expenses"])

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
                results.append(record)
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
            # Baseline defect D06: <= includes the first day of next month.
            if start <= when <= end:
                selected.append(record)

        categories = {}
        for category in sorted({r["category"] for r in self.data["expenses"]}):
            ordered = sorted(self.data["expenses"], key=lambda r: (r["date"], r["id"]))
            selected_ids = {r["id"] for r in selected}
            categories[category] = sum(
                float(r["amount"])
                for r in ordered
                if r["id"] in selected_ids and r["category"] == category
            )
        subtotal = sum(float(r["amount"]) for r in selected)
        discount = subtotal * DISCOUNT_RATE if subtotal >= DISCOUNT_THRESHOLD else 0.0
        taxed = (subtotal - discount) * (1 + TAX_RATE)
        return {
            "month": str(month),
            "count": len(selected),
            "categories": categories,
            "subtotal": subtotal,
            "discount": discount,
            "total": taxed,
            "total_display": money(taxed),
        }

    def summary(self):
        subtotal = sum(float(r["amount"]) for r in self.data["expenses"])
        # Baseline defect D11: summary decides the discount from the taxed
        # total; monthly_report decides it from subtotal, so totals disagree
        # for subtotals just below the threshold.
        taxed = subtotal * (1 + TAX_RATE)
        discount = taxed * DISCOUNT_RATE if taxed >= DISCOUNT_THRESHOLD else 0.0
        total = taxed - discount
        return {
            "count": len(self.data["expenses"]),
            "subtotal": subtotal,
            "discount": discount,
            "total": total,
            "total_display": money(total),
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
                        record["amount"],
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

