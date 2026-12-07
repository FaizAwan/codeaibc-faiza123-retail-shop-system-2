from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from billing.models import SubscriptionPayment
from billing.services import record_success
from core.permissions import roles_required
from tenants.models import Tenant
from website.models import ContactMessage


@login_required
@roles_required("super_admin")
def dashboard(request):
    now = timezone.now()
    status_counts = dict(Tenant.objects.values_list("status").annotate(c=Count("id")))
    month_payments = SubscriptionPayment.objects.filter(
        status=SubscriptionPayment.Status.SUCCESS,
        processed_at__year=now.year, processed_at__month=now.month,
    ).aggregate(total=Sum("amount"))["total"] or 0
    return render(request, "superadmin/dashboard.html", {
        "tenant_count": Tenant.objects.count(),
        "status_counts": status_counts,
        "payments_this_month": month_payments,
        "mrr": Tenant.objects.filter(status="active").count() * 6000,
        "pending_approvals": SubscriptionPayment.objects.filter(
            status=SubscriptionPayment.Status.AWAITING_APPROVAL).count(),
        "unread_messages": ContactMessage.objects.filter(is_read=False).count(),
    })


@login_required
@roles_required("super_admin")
def tenants(request):
    q = request.GET.get("q", "").strip()
    qs = Tenant.objects.all()
    if q:
        qs = qs.filter(name__icontains=q)
    return render(request, "superadmin/tenants.html", {"tenants": qs[:200], "q": q})


@login_required
@roles_required("super_admin")
@require_http_methods(["POST"])
def extend_tenant(request, pk):
    tenant = get_object_or_404(Tenant, pk=pk)
    tenant.extend_one_month()
    return redirect("superadmin:tenants")


@login_required
@roles_required("super_admin")
def approvals(request):
    pending = SubscriptionPayment.objects.select_related("tenant").filter(
        status=SubscriptionPayment.Status.AWAITING_APPROVAL)
    return render(request, "superadmin/approvals.html", {"payments": pending})


@login_required
@roles_required("super_admin")
@require_http_methods(["POST"])
def approve_payment(request, pk):
    payment = get_object_or_404(SubscriptionPayment, pk=pk)
    record_success(payment, approver=request.user)
    return redirect("superadmin:approvals")


@login_required
@roles_required("super_admin")
@require_http_methods(["POST"])
def reject_payment(request, pk):
    payment = get_object_or_404(SubscriptionPayment, pk=pk)
    payment.status = SubscriptionPayment.Status.REJECTED
    payment.note = request.POST.get("note", "")[:255]
    payment.approved_by = request.user
    payment.processed_at = timezone.now()
    payment.save(update_fields=["status", "note", "approved_by", "processed_at", "updated_at"])
    return redirect("superadmin:approvals")


@login_required
@roles_required("super_admin")
def messages_view(request):
    return render(request, "superadmin/messages.html",
                  {"messages_list": ContactMessage.objects.all()[:200]})


@login_required
@roles_required("super_admin")
@require_http_methods(["POST"])
def message_toggle_read(request, pk):
    m = get_object_or_404(ContactMessage, pk=pk)
    m.is_read = not m.is_read
    m.save(update_fields=["is_read", "updated_at"])
    return redirect("superadmin:messages")


@login_required
@roles_required("super_admin")
@require_http_methods(["POST"])
def message_delete(request, pk):
    get_object_or_404(ContactMessage, pk=pk).delete()
    return redirect("superadmin:messages")