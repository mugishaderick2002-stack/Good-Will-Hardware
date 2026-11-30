"""Django forms - pure HTML, no JavaScript."""

from django import forms
from django.core.validators import validate_email

from .models import (
    PASSWORD_VALIDATOR_REGEX,
    PAYMENT_METHODS,
    AdvertisingRequest,
    Category,
    ContactMessage,
    NewsletterSubscriber,
    Product,
    User,
    password_validator,
)

import re

PASSWORD_RE = re.compile(PASSWORD_VALIDATOR_REGEX)
PASSWORD_HELP = "Password must be between 5 and 8 characters long and contain numbers only."


class CustomerRegistrationForm(forms.Form):
    """Customers create an account first: full name, phone, email, password."""

    full_name = forms.CharField(
        label="Full name",
        max_length=150,
        widget=forms.TextInput(attrs={"placeholder": "Your full name", "required": True, "autocomplete": "name"}),
    )
    phone = forms.CharField(
        label="Phone number",
        max_length=40,
        widget=forms.TextInput(attrs={"placeholder": "e.g. 0764176632", "required": True, "autocomplete": "tel"}),
    )
    email = forms.EmailField(
        label="Existing email address",
        widget=forms.EmailInput(attrs={"placeholder": "you@example.com", "required": True, "autocomplete": "email"}),
    )
    password = forms.CharField(
        label="Password",
        min_length=5,
        max_length=8,
        validators=[password_validator],
        help_text=PASSWORD_HELP,
        widget=forms.PasswordInput(attrs={"placeholder": "5-8 numbers", "required": True, "autocomplete": "new-password"}),
    )
    confirm_password = forms.CharField(
        label="Confirm password",
        min_length=5,
        max_length=8,
        widget=forms.PasswordInput(attrs={"placeholder": "Repeat password", "required": True, "autocomplete": "new-password"}),
    )

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        validate_email(email)
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email address already exists. Please log in instead.")
        return email

    def clean_password(self):
        password = self.cleaned_data["password"]
        if not PASSWORD_RE.match(password):
            raise forms.ValidationError(PASSWORD_HELP)
        return password

    def clean(self):
        cleaned = super().clean()
        password = cleaned.get("password")
        confirm = cleaned.get("confirm_password")
        if password and confirm and password != confirm:
            self.add_error("confirm_password", "Passwords do not match.")
        return cleaned


class CustomerLoginForm(forms.Form):
    email = forms.EmailField(
        label="Email address",
        widget=forms.EmailInput(attrs={"placeholder": "you@example.com", "required": True, "autocomplete": "email"}),
    )
    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={"placeholder": "Your password", "required": True, "autocomplete": "current-password"}),
    )


class AdminLoginForm(forms.Form):
    email = forms.EmailField(
        label="Admin email",
        widget=forms.EmailInput(attrs={"placeholder": "hillarytaremwa7@gmail.com", "required": True}),
    )
    password = forms.CharField(
        label="Admin password",
        widget=forms.PasswordInput(attrs={"placeholder": "Admin password", "required": True}),
    )


class CheckoutForm(forms.Form):
    full_name = forms.CharField(label="Full name", max_length=150,
                                widget=forms.TextInput(attrs={"required": True}))
    phone = forms.CharField(label="Phone number", max_length=40,
                            widget=forms.TextInput(attrs={"required": True, "placeholder": "e.g. 0764176632"}))
    email = forms.EmailField(label="Email", required=False)
    address = forms.CharField(label="Delivery address", max_length=255,
                              widget=forms.TextInput(attrs={"required": True, "placeholder": "Street / area in Mbarara"}))
    city = forms.CharField(label="City / town", max_length=100, initial="Mbarara")
    notes = forms.CharField(label="Order notes", required=False, widget=forms.Textarea(attrs={"rows": 3}))
    payment_method = forms.ChoiceField(label="Payment method", choices=PAYMENT_METHODS,
                                       widget=forms.RadioSelect, initial="pay_on_delivery")
    promo_code = forms.CharField(label="Promo code", required=False, max_length=40)


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["name", "email", "phone", "subject", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"required": True}),
            "email": forms.EmailInput(attrs={"required": True}),
            "message": forms.Textarea(attrs={"rows": 4, "required": True}),
        }


class NewsletterForm(forms.ModelForm):
    class Meta:
        model = NewsletterSubscriber
        fields = ["name", "email", "phone"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Your name (optional)"}),
            "email": forms.EmailInput(attrs={"placeholder": "Your email address", "required": True}),
            "phone": forms.TextInput(attrs={"placeholder": "Phone (optional)"}),
        }


class AdvertisingRequestForm(forms.ModelForm):
    class Meta:
        model = AdvertisingRequest
        fields = ["name", "email", "phone", "ad_type", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"required": True}),
            "email": forms.EmailInput(attrs={"required": True}),
            "message": forms.Textarea(attrs={"rows": 4}),
            "ad_type": forms.TextInput(attrs={"placeholder": "Banner ad, video ad, social media, newsletter, promotion..."}),
        }


# --------------------------------------------------------------------------
# Admin panel forms (pure HTML)
# --------------------------------------------------------------------------
class CategoryAdminForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name", "slug", "description", "image", "order", "is_active"]
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}


class ProductAdminForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            "category", "name", "slug", "description", "price", "old_price",
            "stock", "image", "image_url", "is_featured", "is_active",
        ]
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}
