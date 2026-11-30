from django.shortcuts import render

# Create your models here.
from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from .models import (
    Bank,
    Customer,
    CustomerOrder,
    Fee,
    Gateway,
    GatewayAdmin,
    GatewayBankAccount,
    Merchant,
    MerchantBankAccount,
    OrderItem,
    Payment,
    PaymentMethod,
    Payout,
    Refund,
    Settlement,
    Transaction,
)
from .serializers import (
    BankSerializer,
    CustomerOrderSerializer,
    CustomerSerializer,
    FeeSerializer,
    GatewayAdminSerializer,
    GatewayBankAccountSerializer,
    GatewaySerializer,
    MerchantBankAccountSerializer,
    MerchantSerializer,
    OrderItemSerializer,
    PaymentMethodSerializer,
    PaymentSerializer,
    PayoutSerializer,
    RefundSerializer,
    SettlementSerializer,
    TransactionSerializer,
)


class AdminReadOnlyViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [AllowAny]


class AdminManagedViewSet(viewsets.ModelViewSet):
    permission_classes = [AllowAny]
    http_method_names = ["get", "post", "put", "patch", "head", "options"]


class GatewayViewSet(AdminManagedViewSet):
    queryset = Gateway.objects.all()
    serializer_class = GatewaySerializer


class GatewayAdminViewSet(AdminManagedViewSet):
    queryset = GatewayAdmin.objects.all()
    serializer_class = GatewayAdminSerializer


class MerchantViewSet(AdminManagedViewSet):
    queryset = Merchant.objects.all()
    serializer_class = MerchantSerializer


class CustomerViewSet(AdminReadOnlyViewSet):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer


class BankViewSet(AdminManagedViewSet):
    queryset = Bank.objects.all()
    serializer_class = BankSerializer


class MerchantBankAccountViewSet(AdminManagedViewSet):
    queryset = MerchantBankAccount.objects.select_related(
        "merchant", "bank"
    )
    serializer_class = MerchantBankAccountSerializer


class GatewayBankAccountViewSet(AdminManagedViewSet):
    queryset = GatewayBankAccount.objects.select_related(
        "gateway", "bank"
    )
    serializer_class = GatewayBankAccountSerializer


class PaymentMethodViewSet(AdminManagedViewSet):
    queryset = PaymentMethod.objects.all()
    serializer_class = PaymentMethodSerializer


class CustomerOrderViewSet(AdminReadOnlyViewSet):
    queryset = CustomerOrder.objects.select_related(
        "customer", "merchant"
    ).prefetch_related("items")
    serializer_class = CustomerOrderSerializer


class OrderItemViewSet(AdminReadOnlyViewSet):
    queryset = OrderItem.objects.select_related("order")
    serializer_class = OrderItemSerializer


class PaymentViewSet(AdminReadOnlyViewSet):
    queryset = Payment.objects.select_related(
        "order", "method"
    ).order_by("-created_at")
    serializer_class = PaymentSerializer


class TransactionViewSet(AdminReadOnlyViewSet):
    queryset = Transaction.objects.select_related(
        "payment", "bank"
    ).order_by("-transaction_date")
    serializer_class = TransactionSerializer


class RefundViewSet(AdminReadOnlyViewSet):
    queryset = Refund.objects.select_related(
        "payment"
    ).order_by("-created_at")
    serializer_class = RefundSerializer


class FeeViewSet(AdminManagedViewSet):
    queryset = Fee.objects.all().order_by("-effective_date")
    serializer_class = FeeSerializer


class PayoutViewSet(AdminReadOnlyViewSet):
    queryset = Payout.objects.select_related(
        "merchant", "merchant_account", "merchant_account__bank"
    ).order_by("-created_at")
    serializer_class = PayoutSerializer


class SettlementViewSet(AdminReadOnlyViewSet):
    queryset = Settlement.objects.select_related(
        "merchant_account",
        "merchant_account__merchant",
        "merchant_account__bank",
        "admin",
    ).order_by("-created_at")
    serializer_class = SettlementSerializer 
