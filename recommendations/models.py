from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from cats.models import Cat, Tag


class UserPreference(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="recommendation_preferences",
        verbose_name="Пользователь",
    )
    preferred_tags = models.ManyToManyField(Tag, blank=True, related_name="preferred_by", verbose_name="Теги")
    min_age_months = models.PositiveSmallIntegerField("Минимальный возраст", blank=True, null=True)
    max_age_months = models.PositiveSmallIntegerField("Максимальный возраст", blank=True, null=True)
    sex = models.CharField("Пол", max_length=16, choices=Cat.SEX_CHOICES, blank=True)
    breed = models.CharField("Порода", max_length=120, blank=True)
    is_active = models.BooleanField("Активен", default=True)
    updated_at = models.DateTimeField("Обновлен", auto_now=True)

    class Meta:
        verbose_name = "предпочтения пользователя"
        verbose_name_plural = "предпочтения пользователей"

    def clean(self):
        if (
            self.min_age_months is not None
            and self.max_age_months is not None
            and self.min_age_months > self.max_age_months
        ):
            raise ValidationError({"max_age_months": "Максимальный возраст не может быть меньше минимального."})

    def __str__(self):
        return f"Предпочтения {self.user}"


class RecommendationLog(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="recommendation_logs",
        verbose_name="Пользователь",
    )
    cat = models.ForeignKey(Cat, on_delete=models.CASCADE, related_name="recommendation_logs", verbose_name="Кот")
    score = models.DecimalField("Оценка", max_digits=4, decimal_places=3)
    reasons = models.JSONField("Причины", default=list)
    request_hash = models.CharField("Хеш запроса", max_length=64)
    created_at = models.DateTimeField("Создан", auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)
        constraints = [
            models.UniqueConstraint(fields=("user", "cat", "request_hash"), name="unique_cat_per_recommendation_request"),
        ]
        verbose_name = "лог рекомендации"
        verbose_name_plural = "логи рекомендаций"

    def __str__(self):
        return f"{self.user} -> {self.cat} ({self.score})"


class RecommendationFeedback(models.Model):
    LIKE = "like"
    DISLIKE = "dislike"
    HIDE = "hide"
    FEEDBACK_CHOICES = (
        (LIKE, "Нравится"),
        (DISLIKE, "Не нравится"),
        (HIDE, "Скрыть"),
    )

    log = models.OneToOneField(
        RecommendationLog,
        on_delete=models.CASCADE,
        related_name="feedback",
        verbose_name="Лог рекомендации",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="recommendation_feedback",
        verbose_name="Пользователь",
    )
    feedback_type = models.CharField("Тип реакции", max_length=16, choices=FEEDBACK_CHOICES)
    comment = models.TextField("Комментарий", blank=True)
    created_at = models.DateTimeField("Создан", auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)
        verbose_name = "фидбек по рекомендации"
        verbose_name_plural = "фидбек по рекомендациям"

    def clean(self):
        if self.log_id and self.user_id and self.log.user_id != self.user_id:
            raise ValidationError({"log": "Нельзя оценить чужую рекомендацию."})

    def __str__(self):
        return f"{self.user}: {self.feedback_type} для {self.log.cat}"
