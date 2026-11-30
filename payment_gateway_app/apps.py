

from django.apps import AppConfig


class PaymentGatewayAppConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "payment_gateway_app"
    verbose_name = "Payment Gateway Application"
