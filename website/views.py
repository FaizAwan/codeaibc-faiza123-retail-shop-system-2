import json

from django.core.cache import cache
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_http_methods

from .forms import ContactForm


def _page(request, template, title, description, extra=None):
    ctx = {"meta_title": title, "meta_description": description,
           "canonical_path": request.path, "robots": "index,follow"}
    ctx.update(extra or {})
    return render(request, template, ctx)


def home(request):
    return _page(request, "website/home.html",
                 "Point of Sale software for Pakistani shops | POS Shop",
                 "Fast, simple POS and billing software for Pakistani retail shops. "
                 "Barcode billing, stock, reports and cash reconciliation for PKR 6,000 per month.")


def about(request):
    return _page(request, "website/about.html", "About us | POS Shop",
                 "Why we built POS Shop: reliable retail billing software for shop owners in Pakistan.")


def features(request):
    return _page(request, "website/features.html", "Features | POS Shop",
                 "Barcode POS, receipts, inventory, customers, reports and cash reconciliation "
                 "in one retail shop system.")


def services(request):
    return _page(request, "website/services.html", "Services | POS Shop",
                 "Onboarding, data import, training, support and hardware guidance for your POS.")


@require_http_methods(["GET", "POST"])
def contact(request):
    if request.method == "POST":
        ip = request.META.get("REMOTE_ADDR", "unknown")
        key = f"contact-rl:{ip}"
        hits = cache.get(key, 0)
        if hits >= 5:
            return JsonResponse({"ok": False, "data": None, "errors": {},
                                 "message": "Too many messages. Please try again later."}, status=429)
        cache.set(key, hits + 1, 600)
        form = ContactForm(request.POST)
        if form.is_valid():
            if form.cleaned_data.get("website"):  # honeypot tripped: pretend success
                return JsonResponse({"ok": True, "data": None, "errors": None,
                                     "message": "Thanks! We will reply soon."})
            msg = form.save(commit=False)
            msg.ip_address = ip
            msg.save()
            return JsonResponse({"ok": True, "data": None, "errors": None,
                                 "message": "Thanks! We will reply within one business day."})
        return JsonResponse({"ok": False, "data": None,
                             "errors": {k: [str(e) for e in v] for k, v in form.errors.items()},
                             "message": "Please fix the highlighted fields."}, status=400)
    return _page(request, "website/contact.html", "Contact us | POS Shop",
                 "Contact the POS Shop team for demos, setup help and pricing.",
                 {"form": ContactForm()})


def healthz(request):
    return JsonResponse({"ok": True})