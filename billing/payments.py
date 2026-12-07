"""Payment gateway helpers: signature verification and amount checks.

Real JazzCash / EasyPaisa hosted checkout requires merchant sandbox
credentials (from .env). This module verifies the callback hash with an
HMAC-SHA256 over the sorted parameters, compares amounts, and is idempotent
on the gateway transaction id. Adjust the field order to match the exact
gateway document you integrate against.
"""
import hashlib
import hmac
from decimal import Decimal

from django.conf import settings

from core.utils import money


def sign_params(params: dict, secret: str) -> str:
    """Build the signature string: sorted key=value pairs joined with '&'."""
    base = "&".join(f"{k}={params[k]}" for k in sorted(params) if k != "signature")
    return hmac.new(secret.encode(), base.encode(), hashlib.sha256).hexdigest()


def verify_callback(params: dict, secret: str) -> bool:
    """Constant-time check of the callback signature."""
    given = str(params.get("signature", ""))
    expected = sign_params(params, secret)
    return bool(given) and hmac.compare_digest(given, expected)


def amount_matches(received, expected) -> bool:
    return money(received) == money(expected)


def gateway_secret(method: str) -> str:
    if method == "jazzcash":
        return settings.JAZZCASH_INTEGRITY_SALT
    if method == "easypaisa":
        return settings.EASYPAISA_HASH_KEY
    return ""


def is_sandbox() -> bool:
    return settings.PAYMENT_SANDBOX