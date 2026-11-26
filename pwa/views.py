from pathlib import Path

from django.conf import settings
from django.http import FileResponse
from django.views.decorators.http import require_GET


@require_GET
def service_worker(request):

    path = (
        Path(settings.BASE_DIR)
        / 'static'
        / 'pwa'
        / 'service-worker.js'
    )

    response = FileResponse(
        path.open('rb'),
        content_type='application/javascript'
    )

    response['Service-Worker-Allowed'] = '/'
    response['Cache-Control'] = 'no-cache'

    return response


@require_GET
def manifest(request):

    path = (
        Path(settings.BASE_DIR)
        / 'static'
        / 'pwa'
        / 'manifest.json'
    )

    response = FileResponse(
        path.open('rb'),
        content_type='application/manifest+json'
    )

    response['Cache-Control'] = 'no-cache'

    return response
