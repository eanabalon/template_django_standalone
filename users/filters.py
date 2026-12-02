import django_filters

from users.models import User


class UserFilter(django_filters.FilterSet):
    """Ejemplo de django-filter. Más lookups: ver la doc oficial."""

    class Meta:
        model = User
        fields = ["email", "is_active"]
