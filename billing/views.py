import os

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from core.permissions import roles_required

from .forms import BankProofForm
from .models import SubscriptionPayment
from .services import create_bank_payment, ensure_subscription


@login_required
def renew(request):
    """Shown to blocked tenants. Owners pay; cashiers are told to contact the owner."""
    tenant = request.tenant
    form = BankProofForm()
    ensure_subscription(tenant) if tenant else None
    return render(request, "billing/renew.html", {
        "form": form,
        "pending": tenant.subscription_payments.filter(
            status=SubscriptionPayment.Status.AWAITING_APPROVAL) if tenant else [],
    })


@login_required
@roles_required("owner")
@require_http_methods(["POST"])
def submit_bank_proof(request):
    form = BankProofForm(request.POST, request.FILES)
    if not form.is_valid():
        return render(request, "billing/renew.html", {
            "form": form, "pending": request.tenant.subscription_payments.none()}, status=400)
    create_bank_payment(request.tenant, form.cleaned_data["reference"], form.cleaned_data["proof"])
    return redirect("billing:history")


@login_required
@roles_required("owner")
def history(request):
    payments = request.tenant.subscription_payments.all()
    return render(request, "billing/history.html", {"payments": payments})


@login_required
@roles_required("owner", "super_admin")
def invoice(request, pk):
    payment = get_object_or_404(SubscriptionPayment, pk=pk, tenant=request.tenant) \
        if request.tenant else get_object_or_404(SubscriptionPayment, pk=pk)
    return render(request, "billing/invoice.html", {"payment": payment})


@login_required
@roles_required("owner", "super_admin")
def proof_download(request, pk):
    """Proofs are private: served only to the owning tenant or a super admin."""
    payment = get_object_or_404(SubscriptionPayment, pk=pk)
    if request.user.role != "super_admin" and payment.tenant_id != request.tenant.id:
        raise Http404()
    if not payment.proof_file:
        raise Http404()
    path = os.path.join(settings.PRIVATE_MEDIA_ROOT, payment.proof_file.name)
    if not os.path.exists(path):
        raise Http404()
    return FileResponse(open(path, "rb"), as_attachment=True)


@require_http_methods(["POST"])
def gateway_callback(request, method):
    """JazzCash / EasyPaisa server callback. Verifies signature and amount,
    and is idempotent on the gateway transaction id."""
    from django.http import JsonResponse
    from .payments import amount_matches, gateway_secret, verify_callback
    from .services import record_success

    if method not in ("jazzcash", "easypaisa"):
        return HttpResponseBadRequest("unknown method")
    params = request.POST.dict()
    if not verify_callback(params, gateway_secret(method)):
        return JsonResponse({"ok": False, "message": "Invalid signature"}, status=400)
    txn_id = params.get("txn_id", "")
    payment = SubscriptionPayment.objects.filter(gateway_txn_id=txn_id).first()
    if not payment:
        return JsonResponse({"ok": False, "message": "Unknown transaction"}, status=404)
    if not amount_matches(params.get("amount"), payment.amount):
        return JsonResponse({"ok": False, "message": "Amount mismatch"}, status=400)
    if params.get("status") == "success":
        record_success(payment)
    else:
        payment.status = SubscriptionPayment.Status.FAILED
        payment.save(update_fields=["status", "updated_at"])
    return JsonResponse({"ok": True})