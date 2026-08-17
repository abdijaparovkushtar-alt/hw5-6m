from django.core.cache import cache
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.permissions import IsTeacherOrReadOnly
from apps.lesson.models import Lesson
from apps.lesson.serializers import LessonSerializer


class LessonListCreateView(APIView):
    """
    GET /api/v1/lessons/ - Список всех уроков (кэш 5 минут)
    POST /api/v1/lessons/ - Создание нового урока (только для teachers)
    """
    permission_classes = [IsTeacherOrReadOnly]

    def get(self, request):
        cache_key = "lessons_list"
        cached_lessons = cache.get(cache_key)
        if cached_lessons is not None:
            return Response(cached_lessons, status=status.HTTP_200_OK)
        
        lessons = Lesson.objects.all().values('id', 'title', 'description', 'views_count', 'created_at', 'updated_at')
        lessons_list = list(lessons)
        cache.set(cache_key, lessons_list, 300)
        
        return Response(lessons_list, status=status.HTTP_200_OK)

    def post(self, request):
        if getattr(request.user, "role", None) != "teacher":
            return Response(
                {"detail": "У вас нет прав для создания урока."},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = LessonSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        serializer.save()
        cache.delete("lessons_list")
        
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class LessonDetailView(APIView):
    """
    GET /api/v1/lessons/<id>/ - Детали урока + счётчик просмотров
    PUT / PATCH / DELETE - Редактирование и удаление (только для teachers)
    """
    permission_classes = [IsTeacherOrReadOnly]

    def get_lesson_or_404(self, lesson_id):
        try:
            return Lesson.objects.get(id=lesson_id)
        except Lesson.DoesNotExist:
            return None

    def get(self, request, lesson_id):
        lesson = self.get_lesson_or_404(lesson_id)
        if not lesson:
            return Response({"detail": "Урок не найден."}, status=status.HTTP_404_NOT_FOUND)
        
        cache_key = f"lesson_detail_{lesson_id}"
        views_key = f"lesson_views_{lesson_id}"
        
        serializer = LessonSerializer(lesson)
        lesson_data = serializer.data
        
        try:
            current_views = cache.incr(views_key, delta=1)
        except (ValueError, AttributeError):
            current_views = cache.get(views_key, 0) + 1
            cache.set(views_key, current_views, timeout=None)
        
        lesson_data['views_count'] = current_views
        cache.set(cache_key, lesson_data, 600)
        
        return Response(lesson_data, status=status.HTTP_200_OK)

    def put(self, request, lesson_id):
        lesson = self.get_lesson_or_404(lesson_id)
        if not lesson:
            return Response({"detail": "Урок не найден."}, status=status.HTTP_404_NOT_FOUND)
        
        if getattr(request.user, "role", None) != "teacher":
            return Response({"detail": "У вас нет прав."}, status=status.HTTP_403_FORBIDDEN)
        
        serializer = LessonSerializer(lesson, data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        serializer.save()
        cache.delete(f"lesson_detail_{lesson_id}")
        cache.delete("lessons_list")
        
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request, lesson_id):
        lesson = self.get_lesson_or_404(lesson_id)
        if not lesson:
            return Response({"detail": "Урок не найден."}, status=status.HTTP_404_NOT_FOUND)
        
        if getattr(request.user, "role", None) != "teacher":
            return Response({"detail": "У вас нет прав."}, status=status.HTTP_403_FORBIDDEN)
        
        serializer = LessonSerializer(lesson, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        serializer.save()
        cache.delete(f"lesson_detail_{lesson_id}")
        cache.delete("lessons_list")
        
        return Response(serializer.data, status=status.HTTP_200_OK)

    def delete(self, request, lesson_id):
        lesson = self.get_lesson_or_404(lesson_id)
        if not lesson:
            return Response({"detail": "Урок не найден."}, status=status.HTTP_404_NOT_FOUND)
        
        if getattr(request.user, "role", None) != "teacher":
            return Response({"detail": "У вас нет прав."}, status=status.HTTP_403_FORBIDDEN)
        
        lesson.delete()
        cache.delete(f"lesson_detail_{lesson_id}")
        cache.delete("lessons_list")
        
        return Response({"detail": "Урок успешно удалён."}, status=status.HTTP_204_NO_CONTENT)