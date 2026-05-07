from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import MenuItem, Register


class RegisterForm(UserCreationForm):
    class Meta:
        model = Register
        fields = ["username", "name", "age", "email", "password1", "password2"]


class MenuItemForm(forms.ModelForm):
    class Meta:
        model = MenuItem
        fields = ["name", "item", "food_type", "description", "price", "image"]


class PaymentForm(forms.Form):
    customer_name = forms.CharField(max_length=100)
    phone = forms.CharField(max_length=15, required=False)
    card_number = forms.CharField(
        max_length=19,
        widget=forms.TextInput(attrs={"autocomplete": "cc-number"}),
    )
    expiry = forms.CharField(
        max_length=5,
        widget=forms.TextInput(attrs={"placeholder": "MM/YY", "autocomplete": "cc-exp"}),
    )
    cvv = forms.CharField(
        max_length=4,
        widget=forms.PasswordInput(attrs={"autocomplete": "cc-csc"}),
    )

    def clean_card_number(self):
        card_number = self.cleaned_data["card_number"].replace(" ", "")
        if not card_number.isdigit() or len(card_number) < 12:
            raise forms.ValidationError("Enter a valid card number.")
        return card_number

    def clean_cvv(self):
        cvv = self.cleaned_data["cvv"]
        if not cvv.isdigit() or len(cvv) not in (3, 4):
            raise forms.ValidationError("Enter a valid CVV.")
        return cvv
