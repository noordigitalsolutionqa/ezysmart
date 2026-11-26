from django.db import models


class SEOSettings(models.Model):

    site_name = models.CharField(
        max_length=150,
        default='EZY Smart Shop'
    )

    default_title = models.CharField(
        max_length=250,
        default='EZY Smart Shop | Shop Smart. Live Stylish.'
    )

    default_description = models.TextField(
        default=(
            'Discover fashion, beauty and lifestyle '
            'products at EZY Smart Shop.'
        )
    )

    google_verification = models.CharField(
        max_length=250,
        blank=True
    )

    analytics_enabled = models.BooleanField(
        default=False
    )

    def __str__(self):
        return self.site_name


class DailyTraffic(models.Model):

    date = models.DateField(unique=True)

    page_views = models.PositiveBigIntegerField(
        default=0
    )

    sessions = models.PositiveBigIntegerField(
        default=0
    )

    product_views = models.PositiveBigIntegerField(
        default=0
    )

    search_views = models.PositiveBigIntegerField(
        default=0
    )

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return str(self.date)


class ProductTraffic(models.Model):

    product = models.ForeignKey(
        'products.Product',
        on_delete=models.CASCADE,
        related_name='traffic_records'
    )

    date = models.DateField()

    views = models.PositiveBigIntegerField(
        default=0
    )

    class Meta:

        constraints = [
            models.UniqueConstraint(
                fields=['product', 'date'],
                name='unique_daily_product_traffic'
            )
        ]

        ordering = ['-date']

    def __str__(self):
        return f'{self.product_id} - {self.date}'
