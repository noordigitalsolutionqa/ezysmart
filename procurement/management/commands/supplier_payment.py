from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError

from procurement.models import PurchaseOrder
from procurement.services import record_supplier_payment


class Command(BaseCommand):

    help = 'Record an actual supplier payment.'

    def add_arguments(self, parser):

        parser.add_argument('purchase')
        parser.add_argument('amount')
        parser.add_argument('reference')
        parser.add_argument('--username', required=True)

        parser.add_argument(
            '--method',
            choices=['cash', 'upi', 'bank', 'other'],
            default='upi'
        )

    def handle(self, *args, **options):

        try:

            actor = get_user_model().objects.get(
                username=options['username']
            )

            purchase = PurchaseOrder.objects.get(
                number=options['purchase']
            )

            payment = record_supplier_payment(
                purchase.pk,
                options['amount'],
                options['method'],
                options['reference'],
                actor
            )

            self.stdout.write(
                self.style.SUCCESS(
                    f'Payment recorded: {payment.amount}'
                )
            )

        except (
            ValueError,
            ValidationError,
            IntegrityError,
            ArithmeticError,
            PurchaseOrder.DoesNotExist,
            get_user_model().DoesNotExist
        ) as error:

            raise CommandError(str(error))
