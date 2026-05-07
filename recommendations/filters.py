import django_filters

from .models import RecommendationLog


class RecommendationHistoryFilter(django_filters.FilterSet):
    feedback_type = django_filters.CharFilter(method="filter_feedback_type")
    created_after = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = django_filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")

    class Meta:
        model = RecommendationLog
        fields = ("cat", "feedback_type", "created_after", "created_before")

    def filter_feedback_type(self, queryset, name, value):
        return queryset.filter(feedback__feedback_type=value)
