"""Small helpers: money handling and parsing JSON bodies safely."""
import json
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

TWO_PLACES = Decimal("0.01")


def money(value, default=Decimal("0.00")):
    """Parse a value into a 2-dp Decimal. Returns default on bad input."""
    try:
        return Decimal(str(value)).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)
    except (InvalidOperation, TypeError, ValueError):
        return default


def parse_json(request):
    """Return a dict from a JSON body, or None if invalid."""
    try:
        data = json.loads(request.body or b"{}")
    except (ValueError, UnicodeDecodeError):
        return None
    return data if isinstance(data, dict) else None


def int_or(value, default=0):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default