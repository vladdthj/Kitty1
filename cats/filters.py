import django_filters

from .models import Cat


class CatFilter(django_filters.FilterSet):
    tags = django_filters.CharFilter(method="filter_tags")
    min_age = django_filters.NumberFilter(field_name="age_months", lookup_expr="gte")
    max_age = django_filters.NumberFilter(field_name="age_months", lookup_expr="lte")

    class Meta:
        model = Cat
        fields = ("sex", "breed", "min_age", "max_age", "tags")

    def filter_tags(self, queryset, name, value):
        slugs = [slug.strip() for slug in value.split(",") if slug.strip()]
        if not slugs:
            return queryset
        return queryset.filter(tags__slug__in=slugs).distinct()
