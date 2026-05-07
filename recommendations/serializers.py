from django.db import IntegrityError
from rest_framework import serializers

from cats.models import Tag
from cats.serializers import CatSerializer, TagSerializer

from .models import RecommendationFeedback, RecommendationLog, UserPreference


class UserPreferenceSerializer(serializers.ModelSerializer):
    preferred_tags = TagSerializer(many=True, read_only=True)
    preferred_tag_ids = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(),
        many=True,
        required=False,
        write_only=True,
        source="preferred_tags",
    )

    class Meta:
        model = UserPreference
        fields = (
            "id",
            "preferred_tags",
            "preferred_tag_ids",
            "min_age_months",
            "max_age_months",
            "sex",
            "breed",
            "is_active",
            "updated_at",
        )
        read_only_fields = ("updated_at",)

    def validate(self, attrs):
        min_age = attrs.get("min_age_months", getattr(self.instance, "min_age_months", None))
        max_age = attrs.get("max_age_months", getattr(self.instance, "max_age_months", None))
        if min_age is not None and max_age is not None and min_age > max_age:
            raise serializers.ValidationError({"max_age_months": "Максимальный возраст не может быть меньше минимального."})
        preferred_tags = attrs.get("preferred_tags")
        if preferred_tags is not None and len(preferred_tags) > 10:
            raise serializers.ValidationError({"preferred_tag_ids": "Нельзя выбрать больше 10 тегов."})
        return attrs

    def update(self, instance, validated_data):
        tags = validated_data.pop("preferred_tags", None)
        instance = super().update(instance, validated_data)
        if tags is not None:
            instance.preferred_tags.set(tags)
        return instance


class RecommendationLogSerializer(serializers.ModelSerializer):
    cat = CatSerializer(read_only=True)
    feedback_type = serializers.CharField(source="feedback.feedback_type", read_only=True)

    class Meta:
        model = RecommendationLog
        fields = ("id", "cat", "score", "reasons", "feedback_type", "created_at")


class RecommendationFeedbackSerializer(serializers.ModelSerializer):
    class Meta:
        model = RecommendationFeedback
        fields = ("id", "log", "feedback_type", "comment", "created_at")
        read_only_fields = ("created_at",)

    def validate_log(self, log):
        if log.user != self.context["request"].user:
            raise serializers.ValidationError("Нельзя оценить чужую рекомендацию.")
        return log

    def create(self, validated_data):
        validated_data["user"] = self.context["request"].user
        try:
            return super().create(validated_data)
        except IntegrityError as exc:
            raise serializers.ValidationError({"log": "Фидбек по этой рекомендации уже существует."}) from exc
