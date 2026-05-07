from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter

from cats.views import CatViewSet, TagViewSet
from kittygram.views import HomeView
from recommendations.views import PreferenceMeView, RecommendationHistoryDetailView, RecommendationViewSet


router = DefaultRouter()
router.register("cats", CatViewSet, basename="cats")
router.register("tags", TagViewSet, basename="tags")
router.register("recommendations", RecommendationViewSet, basename="recommendations")

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("admin/", admin.site.urls),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
    path("api/preferences/me/", PreferenceMeView.as_view(), name="preferences-me"),
    path("api/recommendations/history/<int:pk>/", RecommendationHistoryDetailView.as_view(), name="recommendation-history-detail"),
    path("api/", include(router.urls)),
    path("api/auth/", include("rest_framework.urls")),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
