from django.contrib.auth.models import Group, Permission
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, status
from rest_framework.permissions import DjangoModelPermissions, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from users.filters import UserFilter
from users.models import User
from users.serializers import UserSerializer


class UserListCreateView(generics.ListCreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = UserFilter
    search_fields = ["email", "username", "first_name", "last_name"]
    ordering_fields = ["id", "email", "created_at"]
    ordering = ["id"]


class UserRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, DjangoModelPermissions]


class UserDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        serializer = UserSerializer(user)
        grupos = list(user.groups.values_list("name", flat=True))
        permisos = Permission.objects.filter(
            Q(group__in=user.groups.all()) | Q(user=user)
        ).distinct()
        return Response(
            {
                **serializer.data,
                "groups": grupos,
                "permissions": list(permisos.values_list("codename", flat=True)),
            }
        )


class UserGroupUpdateView(APIView):
    queryset = User.objects.all()
    permission_classes = [IsAuthenticated, DjangoModelPermissions]

    def patch(self, request, user_id):
        user = get_object_or_404(User, id=user_id)
        for nombre in request.data.get("agregar", []):
            grupo = Group.objects.filter(name=nombre).first()
            if grupo:
                user.groups.add(grupo)
        for nombre in request.data.get("quitar", []):
            grupo = Group.objects.filter(name=nombre).first()
            if grupo:
                user.groups.remove(grupo)
        return Response(
            {
                "usuario": user.email,
                "grupos_actuales": list(user.groups.values_list("name", flat=True)),
            },
            status=status.HTTP_200_OK,
        )


class GroupPermissionUpdateView(APIView):
    queryset = Group.objects.all()
    permission_classes = [IsAuthenticated, DjangoModelPermissions]

    def patch(self, request, group_id):
        group = get_object_or_404(Group, id=group_id)
        for codename in request.data.get("agregar", []):
            permiso = Permission.objects.filter(codename=codename).first()
            if permiso:
                group.permissions.add(permiso)
        for codename in request.data.get("quitar", []):
            permiso = Permission.objects.filter(codename=codename).first()
            if permiso:
                group.permissions.remove(permiso)
        return Response(
            {
                "grupo": group.name,
                "permisos": list(group.permissions.values_list("codename", flat=True)),
            },
            status=status.HTTP_200_OK,
        )
