from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    full_name = models.CharField("ФИО", max_length=255)
    email = models.EmailField("Email", unique=True)
    personal_data_consent = models.BooleanField(
        "Согласие на обработку персональных данных", default=False
    )

    def __str__(self):
        return f"{self.full_name} ({self.username})"


class Category(models.Model):
    name = models.CharField("Название категории", max_length=150, unique=True)

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

    def __str__(self):
        return self.name


class DesignRequest(models.Model):
    STATUS_NEW = "new"
    STATUS_IN_PROGRESS = "in_progress"
    STATUS_DONE = "done"

    STATUS_CHOICES = [
        (STATUS_NEW, "Новая"),
        (STATUS_IN_PROGRESS, "Принято в работу"),
        (STATUS_DONE, "Выполнено"),
    ]

    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name="requests",
        verbose_name="Пользователь",
    )
    title = models.CharField("Название", max_length=200)
    description = models.TextField("Описание")
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name="requests",
        verbose_name="Категория",
    )
    room_photo = models.ImageField(
        "Фото помещения / план", upload_to="requests/rooms/"
    )
    status = models.CharField(
        "Статус", max_length=20, choices=STATUS_CHOICES, default=STATUS_NEW
    )
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)
    admin_comment = models.TextField(
        "Комментарий администратора", blank=True, null=True
    )
    design_photo = models.ImageField(
        "Изображение дизайна",
        upload_to="requests/designs/",
        blank=True,
        null=True,
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Заявка"
        verbose_name_plural = "Заявки"

    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"