from django.db import models


class SearchLog(models.Model):

    query = models.CharField(
        max_length=150,
        db_index=True
    )

    result_count = models.PositiveIntegerField(
        default=0
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True
    )

    class Meta:

        ordering = ['-created_at']

        indexes = [
            models.Index(
                fields=['query', 'created_at']
            )
        ]

    def __str__(self):

        return f'{self.query}: {self.result_count} results'
