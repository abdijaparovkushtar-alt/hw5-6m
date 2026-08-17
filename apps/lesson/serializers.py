from rest_framework import serializers
from apps.lesson.models import Lesson


class LessonSerializer(serializers.ModelSerializer):
    """Сериализатор для модели Lesson."""
    views_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Lesson
        fields = ['id', 'title', 'description', 'views_count', 'created_at', 'updated_at']
        read_only_fields = ['id', 'views_count', 'created_at', 'updated_at']