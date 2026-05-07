from drf_spectacular.utils import extend_schema
from rest_framework import generics, mixins, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from .filters import RecommendationHistoryFilter
from .models import RecommendationLog, UserPreference
from .permissions import IsRecommendationOwner
from .serializers import RecommendationFeedbackSerializer, RecommendationLogSerializer, UserPreferenceSerializer
from .services import RecommendationService


class PreferenceMeView(generics.GenericAPIView):
    name = "Мои предпочтения"
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = UserPreferenceSerializer

    def get_view_name(self):
        return "Мои предпочтения"

    def get_object(self):
        preference, _ = UserPreference.objects.get_or_create(user=self.request.user)
        return preference

    def get(self, request):
        serializer = UserPreferenceSerializer(self.get_object())
        return Response(serializer.data)

    def put(self, request):
        serializer = UserPreferenceSerializer(self.get_object(), data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def patch(self, request):
        serializer = UserPreferenceSerializer(self.get_object(), data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class RecommendationViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    name = "Рекомендации"
    serializer_class = RecommendationLogSerializer
    permission_classes = (permissions.IsAuthenticated, IsRecommendationOwner)
    filterset_class = RecommendationHistoryFilter
    ordering_fields = ("created_at", "score")

    def get_view_name(self):
        action = getattr(self, "action", None)
        if action == "history":
            return "История рекомендаций"
        if action == "feedback":
            return "Фидбек по рекомендации"
        if action == "clear_history":
            return "Очистка истории рекомендаций"
        return "Рекомендации"

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return RecommendationLog.objects.none()
        return RecommendationLog.objects.filter(user=self.request.user).select_related("cat", "user").prefetch_related("cat__tags")

    def list(self, request, *args, **kwargs):
        if request.query_params.get("history") == "true":
            return super().list(request, *args, **kwargs)

        preference, _ = UserPreference.objects.get_or_create(user=request.user)
        if not preference.is_active:
            raise ValidationError({"preferences": "Профиль предпочтений неактивен."})

        service = RecommendationService(request.user, preference)
        logs = service.recommend(request.query_params)
        page = self.paginate_queryset(logs)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(logs, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=("post",), serializer_class=RecommendationFeedbackSerializer)
    def feedback(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=("get",), url_path="history")
    @extend_schema(operation_id="recommendations_history_list")
    def history(self, request):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = RecommendationLogSerializer(page, many=True, context=self.get_serializer_context())
            return self.get_paginated_response(serializer.data)
        serializer = RecommendationLogSerializer(queryset, many=True, context=self.get_serializer_context())
        return Response(serializer.data)

    @action(detail=False, methods=("delete",), url_path="history/clear")
    def clear_history(self, request):
        self.get_queryset().delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class RecommendationHistoryDetailView(generics.GenericAPIView):
    name = "Запись истории рекомендаций"
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = RecommendationLogSerializer

    def get_view_name(self):
        return "Запись истории рекомендаций"

    @extend_schema(operation_id="recommendations_history_detail")
    def get(self, request, pk):
        try:
            log = RecommendationLog.objects.select_related("cat", "user").prefetch_related("cat__tags").get(
                pk=pk,
                user=request.user,
            )
        except RecommendationLog.DoesNotExist:
            return Response({"detail": "Запись истории не найдена."}, status=status.HTTP_404_NOT_FOUND)
        serializer = RecommendationLogSerializer(log, context={"request": request})
        return Response(serializer.data)
