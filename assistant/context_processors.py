from .models import AssistantSettings


def assistant_status(request):

    return {
        'ezy_assistant_enabled':
            AssistantSettings.objects.filter(
                is_enabled=True
            ).exists()
    }
