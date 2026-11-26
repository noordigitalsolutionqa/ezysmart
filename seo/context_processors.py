from .models import SEOSettings


def analytics_preferences(request):

    enabled = SEOSettings.objects.filter(
        analytics_enabled=True
    ).exists()

    return {
        'traffic_analytics_enabled': enabled,
        'traffic_consent_set':
            'traffic_consent' in request.session,
        'traffic_consent':
            request.session.get(
                'traffic_consent', False
            )
    }
