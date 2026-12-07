from django import forms

from .models import Customer, Product


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ["name", "sku", "barcode", "category", "unit", "cost_price",
                  "sale_price", "tax_percent", "stock_quantity",
                  "low_stock_threshold", "is_active"]

    def clean_barcode(self):
        return (self.cleaned_data.get("barcode") or "").strip()

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("sale_price") is not None and cleaned.get("cost_price") is not None:
            if cleaned["sale_price"] < 0:
                self.add_error("sale_price", "Price cannot be negative.")
        return cleaned


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ["name", "phone", "email", "address", "notes"]