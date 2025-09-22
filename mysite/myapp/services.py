from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict

import stripe
from django.conf import settings

from .models import Product, OrderDetail


@dataclass
class CheckoutSessionResult:
    """Simple value object returning Stripe checkout identifiers."""
    session_id: str
    payment_intent: str


class PaymentService:
    """Handles payment provider interactions (Stripe).

    This isolates third-party calls behind a stable interface to keep
    views/controllers slim and testable.
    """
    def __init__(self):
        stripe.api_key = settings.STRIPE_SECRET_KEY

    def create_checkout_session(self, *, product: Product, customer_email: str, success_url: str, cancel_url: str) -> CheckoutSessionResult:
        unit_amount_cents = int((Decimal(str(product.price)) * 100).quantize(Decimal('1'), rounding=ROUND_HALF_UP))
        checkout_session = stripe.checkout.Session.create(
            customer_email=customer_email,
            payment_method_types=['card'],
            line_items=[
                {
                    'price_data': {
                        'currency': settings.STRIPE_CURRENCY,
                        'product_data': {
                            'name': product.name,
                        },
                        'unit_amount': unit_amount_cents,
                    },
                    'quantity': 1,
                }
            ],
            mode='payment',
            success_url=success_url,
            cancel_url=cancel_url,
        )
        return CheckoutSessionResult(session_id=checkout_session.id, payment_intent=checkout_session['payment_intent'])

    def retrieve_session(self, session_id: str):
        """Retrieve a checkout session from Stripe by its identifier."""
        return stripe.checkout.Session.retrieve(session_id)


class OrderService:
    """Coordinates order lifecycle concerns.

    Responsible for starting checkouts, persisting orders, and updating
    domain state after successful payment notifications.
    """
    def __init__(self):
        self.payment_service = PaymentService()

    def start_checkout(self, *, product: Product, customer_email: str, success_url: str, cancel_url: str) -> Dict[str, str]:
        checkout = self.payment_service.create_checkout_session(
            product=product,
            customer_email=customer_email,
            success_url=success_url,
            cancel_url=cancel_url,
        )
        # create local order record
        OrderDetail.objects.create(
            customer_email=customer_email,
            product=product,
            stripe_payment_intent=checkout.payment_intent,
            amount=product.price,
        )

        return {'sessionId': checkout.session_id}

    def mark_order_paid_from_session(self, session_id: str) -> OrderDetail:
        """Mark an order as paid and update product sales totals.

        Looks up the order by Stripe payment intent referenced by the
        supplied session, toggles state, and updates aggregates.
        """
        stripe.api_key = settings.STRIPE_SECRET_KEY
        session = stripe.checkout.Session.retrieve(session_id)
        order = OrderDetail.objects.get(stripe_payment_intent=session.payment_intent)
        order.mark_paid()
        product = order.product
        product.record_sale(order.amount)
        return order


