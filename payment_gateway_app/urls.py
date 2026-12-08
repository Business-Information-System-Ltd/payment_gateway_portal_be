
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    BankViewSet,
    CustomerOrderViewSet,
    CustomerSignupAPIView,
    CustomerViewSet,
    FeeViewSet,
    GatewayAdminViewSet,
    GatewayBankAccountViewSet,
    GatewayViewSet,
    MerchantBankAccountViewSet,
    MerchantViewSet,
    OrderItemViewSet,
    PaymentMethodViewSet,
    PaymentViewSet,
    PayoutViewSet,
    RefundViewSet,
    SettlementViewSet,
    TransactionViewSet,
    CreatePaymentAPIView,
    HealthCheckAPIView,
)

router = DefaultRouter()

router.register("gateways", GatewayViewSet)
router.register("admins", GatewayAdminViewSet)
router.register("merchants", MerchantViewSet)
router.register("customers", CustomerViewSet)
router.register("banks", BankViewSet)

router.register(
    "merchant-bank-accounts",
    MerchantBankAccountViewSet
)

router.register(
    "gateway-bank-accounts",
    GatewayBankAccountViewSet
)

router.register("payment-methods", PaymentMethodViewSet)
router.register("orders", CustomerOrderViewSet)
router.register("order-items", OrderItemViewSet)
router.register("payments", PaymentViewSet)
router.register("transactions", TransactionViewSet)
router.register("refunds", RefundViewSet)
router.register("fees", FeeViewSet)
router.register("payouts", PayoutViewSet)
router.register("settlements", SettlementViewSet)

urlpatterns = [
    path("", include(router.urls)),
    # path("create-payment/", CreatePaymentAPIView.as_view()),
    # path("health/", HealthCheckAPIView.as_view()),
]

urlpatterns = [
    path("customers/signup/", CustomerSignupAPIView.as_view()),
    path("", include(router.urls)),
]