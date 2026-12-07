"""JSON API for products and customers. Every route is tenant-scoped."""
import json

from django.views.decorators.http import require_http_methods

from core.permissions import api_login_required
from core.responses import fail, forbidden, ok
from core.utils import int_or, parse_json

from . import services
from .forms import CustomerForm, ProductForm
from .models import Customer, Product


def _form_errors(form):
    return {k: [str(e) for e in v] for k, v in form.errors.items()}


@api_login_required
def products_list(request):
    q = request.GET.get("q", "").strip()
    page = max(int_or(request.GET.get("page"), 1), 1)
    per = min(max(int_or(request.GET.get("per_page"), 20), 1), 100)
    qs = services.product_queryset(request.tenant, q).order_by("name")
    total = qs.count()
    items = list(qs[(page - 1) * per: page * per])
    include_cost = request.user.role == "owner"
    return ok({
        "items": [services.serialize_product(p, include_cost) for p in items],
        "page": page, "per_page": per, "total": total,
    })


@api_login_required
def product_by_barcode(request, code):
    p = services.find_by_barcode(request.tenant, code)
    if not p:
        return fail("No product found for this barcode.", {"barcode": ["Unknown barcode."]}, 404)
    return ok(services.serialize_product(p, request.user.role == "owner"))


@api_login_required
@require_http_methods(["POST"])
def product_create(request):
    if request.user.role != "owner":
        return forbidden()
    data = parse_json(request)
    if data is None:
        return fail("Invalid JSON.")
    form = ProductForm(data)
    if not form.is_valid():
        return fail("Please fix the highlighted fields.", _form_errors(form))
    try:
        p = services.create_product(request.tenant, form.cleaned_data)
    except services.ServiceError as e:
        return fail(e.message, e.errors)
    return ok(services.serialize_product(p), "Product created.", 201)


@api_login_required
@require_http_methods(["POST", "PUT", "PATCH"])
def product_update(request, pk):
    if request.user.role != "owner":
        return forbidden()
    data = parse_json(request)
    if data is None:
        return fail("Invalid JSON.")
    existing = Product.objects.for_tenant(request.tenant).filter(pk=pk, is_deleted=False).first()
    if not existing:
        return fail("Product not found.", status=404)
    merged = {f: getattr(existing, f) for f in ProductForm.Meta.fields}
    merged.update({k: v for k, v in data.items() if k in ProductForm.Meta.fields})
    form = ProductForm(merged, instance=existing)
    if not form.is_valid():
        return fail("Please fix the highlighted fields.", _form_errors(form))
    try:
        p = services.update_product(request.tenant, pk, form.cleaned_data)
    except services.ServiceError as e:
        return fail(e.message, e.errors)
    return ok(services.serialize_product(p), "Product updated.")


@api_login_required
@require_http_methods(["DELETE", "POST"])
def product_delete(request, pk):
    if request.user.role != "owner":
        return forbidden()
    if not Product.objects.for_tenant(request.tenant).filter(pk=pk, is_deleted=False).exists():
        return fail("Product not found.", status=404)
    services.soft_delete_product(request.tenant, pk)
    return ok(None, "Product removed. Past sales keep their history.")


@api_login_required
def customers_list(request):
    q = request.GET.get("q", "").strip()
    qs = services.customer_queryset(request.tenant, q).order_by("name")[:50]
    return ok({"items": [services.serialize_customer(c) for c in qs]})


@api_login_required
@require_http_methods(["POST"])
def customer_create(request):
    data = parse_json(request)
    if data is None:
        return fail("Invalid JSON.")
    form = CustomerForm(data)
    if not form.is_valid():
        return fail("Please fix the highlighted fields.", _form_errors(form))
    c = services.create_customer(request.tenant, form.cleaned_data)
    return ok(services.serialize_customer(c), "Customer added.", 201)


@api_login_required
@require_http_methods(["POST", "PUT", "PATCH"])
def customer_update(request, pk):
    data = parse_json(request)
    if data is None:
        return fail("Invalid JSON.")
    c = Customer.objects.for_tenant(request.tenant).filter(pk=pk, is_deleted=False).first()
    if not c:
        return fail("Customer not found.", status=404)
    merged = {f: getattr(c, f) for f in CustomerForm.Meta.fields}
    merged.update({k: v for k, v in data.items() if k in CustomerForm.Meta.fields})
    form = CustomerForm(merged, instance=c)
    if not form.is_valid():
        return fail("Please fix the highlighted fields.", _form_errors(form))
    form.save()
    return ok(services.serialize_customer(c), "Customer updated.")