from rest_framework.permissions import BasePermission


class IsRecommendationOwner(BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.user == request.user
