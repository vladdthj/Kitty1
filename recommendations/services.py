import hashlib
import json
from decimal import Decimal

from cats.models import Cat

from .models import RecommendationFeedback, RecommendationLog


class RecommendationService:
    MAX_SCORE = Decimal("1.000")

    def __init__(self, user, preference):
        self.user = user
        self.preference = preference

    def request_hash(self, params):
        payload = {
            "user": self.user.pk,
            "preference": self.preference.pk,
            "tags": sorted(self.preference.preferred_tags.values_list("slug", flat=True)),
            "min_age": self.preference.min_age_months,
            "max_age": self.preference.max_age_months,
            "sex": self.preference.sex,
            "breed": self.preference.breed,
            "params": params,
        }
        raw = json.dumps(payload, sort_keys=True, default=str)
        return hashlib.sha256(raw.encode()).hexdigest()

    def build_queryset(self, params):
        queryset = Cat.objects.select_related("owner").prefetch_related("tags")
        hidden_cat_ids = RecommendationFeedback.objects.filter(
            user=self.user,
            feedback_type=RecommendationFeedback.HIDE,
        ).values_list("log__cat_id", flat=True)
        queryset = queryset.exclude(pk__in=hidden_cat_ids)

        if params.get("exclude_viewed", "false").lower() in ("1", "true", "yes"):
            viewed_ids = RecommendationLog.objects.filter(user=self.user).values_list("cat_id", flat=True)
            queryset = queryset.exclude(pk__in=viewed_ids)

        tag_slugs = [slug.strip() for slug in params.get("tags", "").split(",") if slug.strip()]
        if tag_slugs:
            queryset = queryset.filter(tags__slug__in=tag_slugs).distinct()

        return queryset

    def score_cat(self, cat):
        score = Decimal("0.100")
        reasons = []
        preferred_tag_slugs = set(self.preference.preferred_tags.values_list("slug", flat=True))
        cat_tag_slugs = set(cat.tags.values_list("slug", flat=True))
        matched_tags = sorted(preferred_tag_slugs & cat_tag_slugs)
        if matched_tags:
            score += Decimal("0.450")
            reasons.append(f"Совпали теги: {', '.join(matched_tags)}")

        if self.preference.min_age_months is not None and cat.age_months >= self.preference.min_age_months:
            score += Decimal("0.100")
            reasons.append("Возраст не меньше минимального")
        if self.preference.max_age_months is not None and cat.age_months <= self.preference.max_age_months:
            score += Decimal("0.100")
            reasons.append("Возраст не больше максимального")
        if self.preference.sex and cat.sex == self.preference.sex:
            score += Decimal("0.100")
            reasons.append("Совпал пол")
        if self.preference.breed and cat.breed.lower() == self.preference.breed.lower():
            score += Decimal("0.150")
            reasons.append("Совпала порода")

        disliked = RecommendationFeedback.objects.filter(
            user=self.user,
            log__cat=cat,
            feedback_type=RecommendationFeedback.DISLIKE,
        ).exists()
        if disliked:
            score -= Decimal("0.200")
            reasons.append("Приоритет снижен из-за предыдущей негативной оценки")

        score = max(Decimal("0.000"), min(score, self.MAX_SCORE)).quantize(Decimal("0.001"))
        if not reasons:
            reasons.append("Кот добавлен как потенциально интересный вариант")
        return score, reasons

    def recommend(self, params):
        min_score = Decimal(params.get("min_score", "0"))
        limit = min(int(params.get("limit", 10)), 50)
        request_hash = self.request_hash(params)
        scored = []

        for cat in self.build_queryset(params):
            score, reasons = self.score_cat(cat)
            if score >= min_score:
                scored.append((score, cat, reasons))

        scored.sort(key=lambda item: item[0], reverse=True)
        result = []
        for score, cat, reasons in scored[:limit]:
            log, _ = RecommendationLog.objects.get_or_create(
                user=self.user,
                cat=cat,
                request_hash=request_hash,
                defaults={"score": score, "reasons": reasons},
            )
            result.append(log)
        return result
