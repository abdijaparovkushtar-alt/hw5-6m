from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsTeacherOrReadOnly(BasePermission):
    """
    Позволяет анонимным пользователям и авторизованным читать (GET, HEAD, OPTIONS).
    Создавать, обновлять и удалять могут только авторизованные пользователи с ролью 'teacher'.
    """
    def has_permission(self, request, view):
        # Разрешаем чтение всем (включая анонимных пользователей)
        if request.method in SAFE_METHODS:
            return True

        # Для остальных методов (POST, PUT, PATCH, DELETE) требуется авторизация и роль teacher
        if not request.user or not request.user.is_authenticated:
            return False

        return getattr(request.user, "role", None) == "teacher"