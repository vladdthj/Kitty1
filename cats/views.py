from rest_framework import permissions, viewsets

from .filters import CatFilter
from .models import Cat, Tag
from .permissions import IsOwnerOrReadOnly
from .serializers import CatSerializer, TagSerializer


class TagViewSet(viewsets.ReadOnlyModelViewSet):
    name = "Теги"
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    permission_classes = (permissions.AllowAny,)
    search_fields = ("name", "slug")
    ordering_fields = ("name",)

    def get_view_name(self):
        return "Теги"


class CatViewSet(viewsets.ModelViewSet):
    name = "Коты"
    queryset = Cat.objects.select_related("owner").prefetch_related("tags")
    serializer_class = CatSerializer
    permission_classes = (permissions.IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly)
    filterset_class = CatFilter
    search_fields = ("name", "breed", "description")
    ordering_fields = ("name", "age_months", "created_at")

    def get_view_name(self):
        return "Коты"
