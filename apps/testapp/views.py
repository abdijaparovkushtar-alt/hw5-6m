from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from apps.permissions import IsTeacherOrReadOnly
from apps.testapp.serializers import (
    CustomTokenObtainPairSerializer,
    GoogleAuthSerializer,
    LogoutSerializer,
    RegisterSerializer,
    UserSerializer,
)
from apps.testapp.services import google_auth_service

User = get_user_model()


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        user = serializer.save()
        return Response(
            {
                "message": "Пользователь успешно зарегистрирован",
                "user": UserSerializer(user).data,
            },
            status=status.HTTP_201_CREATED,
        )


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


class LoginView(CustomTokenObtainPairView):
    pass


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = LogoutSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response({"detail": "Успешный выход. Токен аннулирован."}, status=status.HTTP_205_RESET_CONTENT)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data, status=status.HTTP_200_OK)


class GoogleAuthView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = GoogleAuthSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            payload = google_auth_service(serializer.validated_data['code'])
        except Exception as exc:
            return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(payload, status=status.HTTP_200_OK)


from django.contrib.auth import get_user_model
from django.views.decorators.http import require_http_methods
from django.core.cache import cache
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from apps.permissions import IsTeacherOrReadOnly
from apps.testapp.models import Lesson
from apps.testapp.serializers import (
    CustomTokenObtainPairSerializer,
    GoogleAuthSerializer,
    LessonSerializer,
    LogoutSerializer,
    RegisterSerializer,
    UserSerializer,
)
from apps.testapp.services import google_auth_service

User = get_user_model()


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        user = serializer.save()
        return Response(
            {
                "message": "Пользователь успешно зарегистрирован",
                "user": UserSerializer(user).data,
            },
            status=status.HTTP_201_CREATED,
        )


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


class LoginView(CustomTokenObtainPairView):
    pass


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = LogoutSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response({"detail": "Успешный выход. Токен аннулирован."}, status=status.HTTP_205_RESET_CONTENT)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data, status=status.HTTP_200_OK)


class GoogleAuthView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = GoogleAuthSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            payload = google_auth_service(serializer.validated_data['code'])
        except Exception as exc:
            return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(payload, status=status.HTTP_200_OK)


class LessonListCreateView(APIView):
    """
    GET /api/v1/lessons/ - Список всех уроков (кэш 5 минут)
    POST /api/v1/lessons/ - Создание нового урока (только для teachers)
    """
    permission_classes = [IsTeacherOrReadOnly]

    def get(self, request):
        """Получить список уроков из кэша или БД."""
        cache_key = "lessons_list"
        
        # Пытаемся получить из Redis
        cached_lessons = cache.get(cache_key)
        if cached_lessons is not None:
            return Response(cached_lessons, status=status.HTTP_200_OK)
        
        # Если нет в Redis, берём из БД
        lessons = Lesson.objects.all().values('id', 'title', 'description', 'views_count', 'created_at', 'updated_at')
        lessons_list = list(lessons)
        
        # Сохраняем в Redis на 5 минут (300 секунд)
        cache.set(cache_key, lessons_list, 300)
        
        return Response(lessons_list, status=status.HTTP_200_OK)

    def post(self, request):
        """Создать новый урок (только для teachers)."""
        # Проверяем, что пользователь учитель
        if getattr(request.user, "role", None) != "teacher":
            return Response(
                {"detail": "У вас нет прав для создания урока."},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = LessonSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        lesson = serializer.save()
        
        # Очищаем кэш списка уроков
        cache.delete("lessons_list")
        
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class LessonDetailView(APIView):
    """
    GET /api/v1/lessons/<id>/ - Получить детали урока + увеличить счётчик просмотров
    PUT /api/v1/lessons/<id>/ - Обновить урок (только для teachers)
    PATCH /api/v1/lessons/<id>/ - Частичное обновление урока (только для teachers)
    DELETE /api/v1/lessons/<id>/ - Удалить урок (только для teachers)
    """
    permission_classes = [IsTeacherOrReadOnly]

    def get_lesson_or_404(self, lesson_id):
        """Получить урок или вернуть 404."""
        try:
            return Lesson.objects.get(id=lesson_id)
        except Lesson.DoesNotExist:
            return None

    def get(self, request, lesson_id):
        """Получить детали урока и увеличить счётчик просмотров."""
        lesson = self.get_lesson_or_404(lesson_id)
        if not lesson:
            return Response(
                {"detail": "Урок не найден."},
                status=status.HTTP_404_NOT_FOUND
            )
        
        cache_key = f"lesson_detail_{lesson_id}"
        views_key = f"lesson_views_{lesson_id}"
        
        # Получаем данные урока
        serializer = LessonSerializer(lesson)
        lesson_data = serializer.data
        
        # Увеличиваем счётчик просмотров в Redis (атомарно)
        # Пытаемся использовать incr (работает для Redis), если не работает - используем get/set
        try:
            current_views = cache.incr(views_key, delta=1)
        except (ValueError, AttributeError):
            # Fallback для locmem cache backend
            current_views = cache.get(views_key, 0) + 1
            cache.set(views_key, current_views, timeout=None)
        
        # Сохраняем/обновляем кэш деталей на 10 минут (600 секунд)
        lesson_data['views_count'] = current_views
        cache.set(cache_key, lesson_data, 600)
        
        return Response(lesson_data, status=status.HTTP_200_OK)

    def put(self, request, lesson_id):
        """Полностью обновить урок."""
        lesson = self.get_lesson_or_404(lesson_id)
        if not lesson:
            return Response(
                {"detail": "Урок не найден."},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Проверяем, что пользователь учитель
        if getattr(request.user, "role", None) != "teacher":
            return Response(
                {"detail": "У вас нет прав для изменения этого урока."},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = LessonSerializer(lesson, data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        serializer.save()
        
        # Очищаем кэш этого урока и кэш списка
        cache.delete(f"lesson_detail_{lesson_id}")
        cache.delete("lessons_list")
        
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request, lesson_id):
        """Частично обновить урок."""
        lesson = self.get_lesson_or_404(lesson_id)
        if not lesson:
            return Response(
                {"detail": "Урок не найден."},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Проверяем, что пользователь учитель
        if getattr(request.user, "role", None) != "teacher":
            return Response(
                {"detail": "У вас нет прав для изменения этого урока."},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = LessonSerializer(lesson, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        serializer.save()
        
        # Очищаем кэш этого урока и кэш списка
        cache.delete(f"lesson_detail_{lesson_id}")
        cache.delete("lessons_list")
        
        return Response(serializer.data, status=status.HTTP_200_OK)

    def delete(self, request, lesson_id):
        """Удалить урок."""
        lesson = self.get_lesson_or_404(lesson_id)
        if not lesson:
            return Response(
                {"detail": "Урок не найден."},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Проверяем, что пользователь учитель
        if getattr(request.user, "role", None) != "teacher":
            return Response(
                {"detail": "У вас нет прав для удаления этого урока."},
                status=status.HTTP_403_FORBIDDEN
            )
        
        lesson.delete()
        
        # Очищаем кэш этого урока и кэш списка
        cache.delete(f"lesson_detail_{lesson_id}")
        cache.delete("lessons_list")
        
        return Response(
            {"detail": "Урок успешно удалён."},
            status=status.HTTP_204_NO_CONTENT
        )
