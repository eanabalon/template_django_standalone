from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from users.views import (
    GroupPermissionUpdateView,
    UserDetailView,
    UserGroupUpdateView,
    UserListCreateView,
    UserRetrieveUpdateDestroyView,
)

urlpatterns = [
    path("token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("user/me/", UserDetailView.as_view(), name="user_detail"),
    path("users/", UserListCreateView.as_view(), name="user-list-create"),
    path("users/<int:pk>/", UserRetrieveUpdateDestroyView.as_view(), name="user-detail"),
    path("users/<int:user_id>/grupos/", UserGroupUpdateView.as_view(), name="user-group-update"),
    path(
        "groups/<int:group_id>/permisos/",
        GroupPermissionUpdateView.as_view(),
        name="group-permissions-update",
    ),
]
