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