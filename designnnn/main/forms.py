import re
import os
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from .models import CustomUser
from .models import DesignRequest
from .models import CustomUser, DesignRequest, Category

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

MAX_FILE_SIZE = 2 * 1024 * 1024  # 2 МБ
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp"}


class DesignRequestForm(forms.ModelForm):
    class Meta:
        model = DesignRequest
        fields = ["title", "description", "category", "room_photo"]
        labels = {
            "title": "Название заявки",
            "description": "Описание",
            "category": "Категория",
            "room_photo": "Фото или план помещения (до 2 МБ: jpg, jpeg, png, bmp)",
        }
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "room_photo": forms.FileInput(attrs={"class": "form-control"}),
        }

    def clean_room_photo(self):
        photo = self.cleaned_data.get("room_photo")
        if not photo:
            raise ValidationError("Необходимо прикрепить фото или план помещения.")

        ext = os.path.splitext(photo.name)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise ValidationError(
                "Допустимые форматы файла: jpg, jpeg, png, bmp."
            )

        if photo.size > MAX_FILE_SIZE:
            raise ValidationError(
                "Размер файла не должен превышать 2 МБ."
            )

        return photo

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name"]
        labels = {
            "name": "Название категории",
        }
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
        }


class TakeInProgressForm(forms.ModelForm):
    admin_comment = forms.CharField(
        label="Комментарий администратора",
        required=True,
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 3}),
    )

    class Meta:
        model = DesignRequest
        fields = ["admin_comment"]

    def clean_admin_comment(self):
        comment = self.cleaned_data.get("admin_comment", "").strip()
        if not comment:
            raise ValidationError("Необходимо указать комментарий администратора.")
        return comment


class CompleteRequestForm(forms.ModelForm):
    design_photo = forms.ImageField(
        label="Изображение дизайна (до 2 МБ: jpg, jpeg, png, bmp)",
        required=True,
        widget=forms.FileInput(attrs={"class": "form-control"}),
    )

    class Meta:
        model = DesignRequest
        fields = ["design_photo"]

    def clean_design_photo(self):
        photo = self.cleaned_data.get("design_photo")
        if not photo:
            raise ValidationError("Необходимо загрузить изображение дизайна.")

        ext = os.path.splitext(photo.name)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise ValidationError(
                "Допустимые форматы файла: jpg, jpeg, png, bmp."
            )

        if photo.size > MAX_FILE_SIZE:
            raise ValidationError(
                "Размер файла не должен превышать 2 МБ."
            )

        return photo