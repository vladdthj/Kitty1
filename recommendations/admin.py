from django.contrib import admin

from .models import RecommendationFeedback, RecommendationLog, UserPreference


@admin.register(UserPreference)
class UserPreferenceAdmin(admin.ModelAdmin):
    list_display = ("user", "min_age_months", "max_age_months", "sex", "breed", "is_active", "updated_at")
    list_filter = ("is_active", "sex", "breed")
    search_fields = ("user__username", "breed")
    filter_horizontal = ("preferred_tags",)


@admin.register(RecommendationLog)
class RecommendationLogAdmin(admin.ModelAdmin):
    list_display = ("user", "cat", "score", "created_at")
    list_filter = ("created_at",)
    search_fields = ("user__username", "cat__name")


@admin.register(RecommendationFeedback)
class RecommendationFeedbackAdmin(admin.ModelAdmin):
    list_display = ("user", "log", "feedback_type", "created_at")
    list_filter = ("feedback_type", "created_at")
    search_fields = ("user__username", "log__cat__name", "comment")
