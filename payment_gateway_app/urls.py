from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    BankViewSet,
    CreatePaymentAPIView,
    CustomerCartAPIView,
    CustomerCartItemAddAPIView,
    CustomerCartItemDetailAPIView,
    CustomerLoginAPIView,
    CustomerOrderViewSet,
    CustomerSignupAPIView,
    CustomerViewSet,
    FeeViewSet,
    GatewayAdminViewSet,
    GatewayBankAccountViewSet,
    GatewayViewSet,
    HealthCheckAPIView,
    MerchantBankAccountViewSet,
    MerchantLoginAPIView,
    MerchantViewSet,
    OrderItemViewSet,
    PaymentMethodViewSet,
    PaymentViewSet,
    PayoutViewSet,
    PortalMeAPIView,
    ProductViewSet,
    RefundViewSet,
    SettlementViewSet,
    TransactionViewSet,
)

router = DefaultRouter()

router.register("gateways", GatewayViewSet, basename="gateway")
router.register("gateway-admins", GatewayAdminViewSet, basename="gateway-admin")
router.register("merchants", MerchantViewSet, basename="merchant")
router.register("customers", CustomerViewSet, basename="customer")
router.register("banks", BankViewSet, basename="bank")
router.register(
    "merchant-bank-accounts",
    MerchantBankAccountViewSet,
    basename="merchant-bank-account",
)
router.register(
    "gateway-bank-accounts",
    GatewayBankAccountViewSet,
    basename="gateway-bank-account",
)
router.register("payment-methods", PaymentMethodViewSet, basename="payment-method")
router.register("orders", CustomerOrderViewSet, basename="customer-order")
router.register("order-items", OrderItemViewSet, basename="order-item")
router.register("payments", PaymentViewSet, basename="payment")
router.register("transactions", TransactionViewSet, basename="transaction")
router.register("refunds", RefundViewSet, basename="refund")
router.register("fees", FeeViewSet, basename="fee")
router.register("payouts", PayoutViewSet, basename="payout")
router.register("settlements", SettlementViewSet, basename="settlement")
router.register("products", ProductViewSet, basename="product")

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

    # Customer cart
    path(
        "cart/",
        CustomerCartAPIView.as_view(),
        name="customer-cart",
    ),
    path(
        "cart/items/",
        CustomerCartItemAddAPIView.as_view(),
        name="customer-cart-item-add",
    ),
    path(
        "cart/items/<int:item_id>/",
        CustomerCartItemDetailAPIView.as_view(),
        name="customer-cart-item-detail",
    ),

    # Include the router once.
    path("", include(router.urls)),
]