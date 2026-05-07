from rest_framework import serializers

from .models import Cat, Tag


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ("id", "name", "slug")


class CatSerializer(serializers.ModelSerializer):
    owner = serializers.StringRelatedField(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    tag_ids = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(),
        many=True,
        required=False,
        write_only=True,
        source="tags",
    )

    class Meta:
        model = Cat
        fields = (
            "id",
            "owner",
            "name",
            "age_months",
            "sex",
            "breed",
            "description",
            "image",
            "tags",
            "tag_ids",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("created_at", "updated_at")

    def create(self, validated_data):
        tags = validated_data.pop("tags", [])
        cat = Cat.objects.create(owner=self.context["request"].user, **validated_data)
        cat.tags.set(tags)
        return cat

    def update(self, instance, validated_data):
        tags = validated_data.pop("tags", None)
        instance = super().update(instance, validated_data)
        if tags is not None:
            instance.tags.set(tags)
        return instance
