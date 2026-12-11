from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    BankViewSet,
    CustomerOrderViewSet,
    CustomerSignupAPIView,
    CustomerViewSet,
    CustomerSignupAPIView,
    CustomerLoginAPIView,
    FeeViewSet,
    GatewayAdminViewSet,
    GatewayBankAccountViewSet,
    GatewayViewSet,
    MerchantBankAccountViewSet,
    MerchantLoginAPIView,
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
    PortalMeAPIView,
)


router = DefaultRouter()

router.register(
    r"gateways",
    GatewayViewSet,
    basename="gateway",
)

router.register(
    r"gateway-admins",
    GatewayAdminViewSet,
    basename="gateway-admin",
)

router.register(
    r"merchants",
    MerchantViewSet,
    basename="merchant",
)

router.register(
    r"customers",
    CustomerViewSet,
    basename="customer",
)

router.register(
    r"banks",
    BankViewSet,
    basename="bank",
)

router.register(
    r"merchant-bank-accounts",
    MerchantBankAccountViewSet,
    basename="merchant-bank-account",
)

router.register(
    r"gateway-bank-accounts",
    GatewayBankAccountViewSet,
    basename="gateway-bank-account",
)

router.register(
    r"payment-methods",
    PaymentMethodViewSet,
    basename="payment-method",
)

router.register(
    r"orders",
    CustomerOrderViewSet,
    basename="customer-order",
)

router.register(
    r"order-items",
    OrderItemViewSet,
    basename="order-item",
)

router.register(
    r"payments",
    PaymentViewSet,
    basename="payment",
)

router.register(
    r"transactions",
    TransactionViewSet,
    basename="transaction",
)

router.register(
    r"refunds",
    RefundViewSet,
    basename="refund",
)

router.register(
    r"fees",
    FeeViewSet,
    basename="fee",
)

router.register(
    r"payouts",
    PayoutViewSet,
    basename="payout",
)

router.register(
    r"settlements",
    SettlementViewSet,
    basename="settlement",
)


urlpatterns = [
     path(
        "merchants/login/",
        MerchantLoginAPIView.as_view(),
        name="merchant-login",
    ),
    path(
        "health/",
        HealthCheckAPIView.as_view(),
        name="health-check",
    ),
    path(
        "customer/signup/",
        CustomerSignupAPIView.as_view(),
        name="customer-signup",
    ),
    path(
        "customer/login/",
        CustomerLoginAPIView.as_view(),
        name="customer-login",
    ),
    path(
        "customer/payments/create/",
        CreatePaymentAPIView.as_view(),
        name="payment-create",
    ),
    path(
    "auth/me/",
    PortalMeAPIView.as_view(),
    name="portal-me",
),

    # Include the router once, after explicit paths.
    path("", include(router.urls)),
]