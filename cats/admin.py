from django.contrib import admin

from .models import Cat, Tag


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name", "slug")


@admin.register(Cat)
class CatAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "age_months", "sex", "breed")
    list_filter = ("sex", "breed", "tags")
    search_fields = ("name", "breed", "description", "owner__username")
    filter_horizontal = ("tags",)
