"""PocketLedger demo fixture.

The tagged baseline is intentionally imperfect; the sealed head is the
measured result of the 12-pass BetterLoop demo. Do not use it for real
money or sensitive records.
"""

from .core import Ledger, LedgerError

__all__ = ["Ledger", "LedgerError"]
__version__ = "1.0.0"
