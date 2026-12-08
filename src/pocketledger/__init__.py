"""PocketLedger demo fixture.

This package is intentionally imperfect at the tagged baseline. It exists
so improvements can be measured in public; do not use it for real money.
"""

from .core import Ledger, LedgerError

__all__ = ["Ledger", "LedgerError"]
__version__ = "0.1.0"
