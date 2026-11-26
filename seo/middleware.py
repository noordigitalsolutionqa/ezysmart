import logging

from django.db import transaction
from django.db.models import F
from django.utils import timezone

from products.models import Product

from .models import (
    SEOSettings,
    DailyTraffic,
    ProductTraffic
)

logger = logging.getLogger(__name__)


class TrafficMiddleware:

    TRACKED_VIEWS = {
        'home',
        'products:list',
        'products:detail',
        'discovery:search'
    }

    def __init__(self, get_response):

        self.get_response = get_response

    def __call__(self, request):

        response = self.get_response(request)

        try:

            self.track(request, response)

        except Exception:

            logger.exception(
                'Traffic analytics recording failed.'
            )

        return response

    def track(self, request, response):

        if request.method != 'GET':
            return

        if response.status_code != 200:
            return

        if request.user.is_staff:
            return

        if request.headers.get('DNT') == '1':
            return

        if request.headers.get('Sec-GPC') == '1':
            return

        match = request.resolver_match

        if not match:
            return

        if match.view_name not in self.TRACKED_VIEWS:
            return

        agent = request.headers.get(
            'User-Agent', ''
        ).lower()

        if any(
            word in agent
            for word in (
                'bot', 'crawler', 'spider',
                'headless', 'preview'
            )
        ):
            return

        if not SEOSettings.objects.filter(
            analytics_enabled=True
        ).exists():
            return

        if not request.session.get(
            'traffic_consent', False
        ):
            return

        today = timezone.localdate()

        date_key = today.isoformat()

        new_session = (
            request.session.get(
                'traffic_session_date'
            ) != date_key
        )

        is_product = (
            match.view_name == 'products:detail'
        )

        is_search = (
            match.view_name == 'discovery:search'
        )

        with transaction.atomic():

            record, _ = DailyTraffic.objects.get_or_create(
                date=today
            )

            DailyTraffic.objects.filter(
                pk=record.pk
            ).update(
                page_views=F('page_views') + 1,
                sessions=F('sessions') + int(new_session),
                product_views=F('product_views') + int(is_product),
                search_views=F('search_views') + int(is_search)
            )

            if is_product:

                product = Product.objects.filter(
                    slug=match.kwargs.get('slug'),
                    is_active=True,
                    category__is_active=True
                ).first()

                if product:

                    item, _ = ProductTraffic.objects.get_or_create(
                        product=product,
                        date=today
                    )

                    ProductTraffic.objects.filter(
                        pk=item.pk
                    ).update(
                        views=F('views') + 1
                    )

        request.session[
            'traffic_session_date'
        ] = date_key
