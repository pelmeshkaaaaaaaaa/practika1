import re
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from .models import CustomUser


class RegistrationForm(UserCreationForm):
    full_name = forms.CharField(
        label="ФИО",
        max_length=255,
        required=True,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    username = forms.CharField(
        label="Логин",
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    email = forms.EmailField(
        label="Email",
        required=True,
        widget=forms.EmailInput(attrs={"class": "form-control"}),
    )
    personal_data_consent = forms.BooleanField(
        label="Согласие на обработку персональных данных",
        required=True,
        error_messages={"required": "Необходимо согласие на обработку персональных данных."},
    )

    class Meta:
        model = CustomUser
        fields = ("full_name", "username", "email", "personal_data_consent")

    def clean_full_name(self):
        value = self.cleaned_data["full_name"].strip()
        if not re.fullmatch(r"[А-Яа-яЁё\s-]+", value):
            raise ValidationError(
                "ФИО должно содержать только кириллические буквы, пробелы и дефис."
            )
        return value

    def clean_username(self):
        value = self.cleaned_data["username"].strip()
        if not re.fullmatch(r"[A-Za-z-]+", value):
            raise ValidationError(
                "Логин должен содержать только латинские буквы и дефис."
            )
        if CustomUser.objects.filter(username=value).exists():
            raise ValidationError("Пользователь с таким логином уже существует.")
        return value