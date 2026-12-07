"""Consistent JSON responses: { ok, data, errors, message }."""
from django.http import JsonResponse


def ok(data=None, message="", status=200):
    return JsonResponse({"ok": True, "data": data, "errors": None, "message": message}, status=status)


def fail(message="Request failed", errors=None, status=400):
    return JsonResponse(
        {"ok": False, "data": None, "errors": errors or {}, "message": message}, status=status
    )


def forbidden(message="You do not have permission for this action."):
    return fail(message, status=403)


def payment_required(message="Your subscription is not active. Please renew."):
    return fail(message, status=402)