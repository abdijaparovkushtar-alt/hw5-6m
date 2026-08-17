from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class Lesson(models.Model):
    """Модель урока."""
    title = models.CharField(max_length=255, verbose_name="Название урока")
    description = models.TextField(verbose_name="Описание урока")
    views_count = models.PositiveIntegerField(default=0, verbose_name="Счётчик просмотров")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")

    class Meta:
        verbose_name = "Урок"
        verbose_name_plural = "Уроки"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class UserManager(BaseUserManager):
    """Кастомный менеджер пользователей для работы с email вместо username."""

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("The Email field must be set")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", "teacher")

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = "student", "Студент"
        TEACHER = "teacher", "Преподаватель"

    username = None  # Убираем стандартный username
    email = models.EmailField(unique=True, blank=False, null=False)
    role = models.CharField(
        max_length=10, choices=Role.choices, default=Role.STUDENT
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []  # Убираем email из REQUIRED_FIELDS, так как он USERNAME_FIELD

    objects = UserManager()

    def __str__(self):
        return f"{self.email} ({self.role})"
