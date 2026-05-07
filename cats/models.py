from django.conf import settings
from django.db import models


class Tag(models.Model):
    name = models.CharField("Название", max_length=80)
    slug = models.SlugField("Slug", max_length=90, unique=True)

    class Meta:
        ordering = ("name",)
        verbose_name = "тег"
        verbose_name_plural = "теги"

    def __str__(self):
        return self.name


class Cat(models.Model):
    SEX_MALE = "male"
    SEX_FEMALE = "female"
    SEX_UNKNOWN = "unknown"
    SEX_CHOICES = (
        (SEX_MALE, "Кот"),
        (SEX_FEMALE, "Кошка"),
        (SEX_UNKNOWN, "Неизвестно"),
    )

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="cats",
        verbose_name="Владелец",
    )
    name = models.CharField("Кличка", max_length=80)
    age_months = models.PositiveSmallIntegerField("Возраст в месяцах")
    sex = models.CharField("Пол", max_length=16, choices=SEX_CHOICES, default=SEX_UNKNOWN)
    breed = models.CharField("Порода", max_length=120, blank=True)
    description = models.TextField("Описание", blank=True)
    image = models.ImageField("Фото", upload_to="cats/", blank=True, null=True)
    tags = models.ManyToManyField(Tag, blank=True, related_name="cats", verbose_name="Теги")
    created_at = models.DateTimeField("Создан", auto_now_add=True)
    updated_at = models.DateTimeField("Обновлен", auto_now=True)

    class Meta:
        ordering = ("name",)
        verbose_name = "кот"
        verbose_name_plural = "коты"

    def __str__(self):
        return self.name
