from auditlog.registry import auditlog
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from timestamps.models import SoftDeletes, Timestampable


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("El email debe ser proporcionado")

        email = self.normalize_email(email)
        if not extra_fields.get("username"):
            extra_fields["username"] = self._username_from_email(email)

        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_superadmin", True)
        return self.create_user(email, password, **extra_fields)

    def _username_from_email(self, email):
        base = (email.split("@", 1)[0] or "").strip().lower()[:30] or "user"
        candidate = base
        index = 2
        while self.model.objects.filter(username=candidate).exists():
            suffix = str(index)
            candidate = f"{base[: max(0, 30 - len(suffix))]}{suffix}" or f"user{suffix}"
            index += 1
        return candidate


class User(Timestampable, SoftDeletes, AbstractBaseUser, PermissionsMixin):
    username = models.CharField(max_length=30, blank=True)
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=30, blank=True)
    last_name = models.CharField(max_length=30, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superadmin = models.BooleanField(default=False)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    class Meta:
        db_table = "user"

    def save(self, *args, **kwargs):
        if self.email and not self.username:
            self.username = (self.email.split("@", 1)[0] or "").strip().lower()[:30]
        super().save(*args, **kwargs)

    def __str__(self):
        return self.email


auditlog.register(
    User,
    include_fields=[
        "email",
        "username",
        "password",
        "first_name",
        "last_name",
        "is_active",
        "is_staff",
        "is_superadmin",
        "is_superuser",
    ],
    mask_fields=["password"],
)
