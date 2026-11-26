from django.db import models


class AssistantSettings(models.Model):

    name = models.CharField(
        max_length=100,
        default='EZY AI'
    )

    is_enabled = models.BooleanField(default=False)

    welcome_message = models.TextField(
        default=(
            'Hello! I am EZY AI, your shopping assistant. '
            'How can I help you today?'
        )
    )

    support_message = models.TextField(
        default=(
            'Please contact our customer support team '
            'for further assistance.'
        )
    )

    def __str__(self):
        return self.name


class KnowledgeEntry(models.Model):

    question = models.CharField(max_length=250)

    keywords = models.TextField(
        help_text='Separate keywords or phrases with commas.'
    )

    answer = models.TextField()

    priority = models.PositiveIntegerField(default=0)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:

        ordering = ['-priority', 'pk']

        verbose_name_plural = 'Knowledge entries'

    def __str__(self):
        return self.question
