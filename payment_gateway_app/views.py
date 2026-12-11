from django.core.serializers import python
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser, AllowAny
from rest_framework.views import APIView
from rest_framework import generics, permissions

from django.core import signing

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
    CustomerSignupSerializer,
    CustomerLoginSerializer,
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
    PaymentCreateSerializer,
)


class AdminReadOnlyViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [AllowAny]


class AdminManagedViewSet(viewsets.ModelViewSet):
    permission_classes = [AllowAny]

    http_method_names = [
        "get",
        "post",
        "delete",
        "put",
        "patch",
        "head",
        "options",
    ]


class GatewayViewSet(AdminManagedViewSet):
    queryset = Gateway.objects.all()
    serializer_class = GatewaySerializer


class GatewayAdminViewSet(AdminManagedViewSet):
    queryset = GatewayAdmin.objects.all()
    serializer_class = GatewayAdminSerializer


class MerchantViewSet(AdminManagedViewSet):
    queryset = Merchant.objects.select_related("gateway").all()
    serializer_class = MerchantSerializer

class MerchantLoginAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get("email", "").strip()
        password = request.data.get("password", "")

        if not email or not password:
            return Response(
                {"detail": "Email and password are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        merchant = Merchant.objects.filter(email__iexact=email).first()

        if merchant is None or not merchant.check_password(password):
            return Response(
                {"detail": "Invalid email or password."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        token = signing.dumps(
            {"merchant_id": merchant.id, "type": "merchant"},
            salt="merchant-auth",
        )

        return Response(
            {
                "message": "Login successful.",
                "token": token,
                "merchant": {
                    "id": merchant.id,
                    "gateway": merchant.gateway_id,
                    "shop_name": merchant.shop_name,
                    "owner_name": merchant.owner_name,
                    "business_name": merchant.business_name,
                    "phone": merchant.phone,
                    "email": merchant.email,
                    "status": merchant.status,
                },
            },
            status=status.HTTP_200_OK,
        )


class CustomerViewSet(AdminReadOnlyViewSet):
    queryset = Customer.objects.select_related("merchant").all()
    serializer_class = CustomerSerializer

class CustomerSignupAPIView(generics.CreateAPIView):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    permission_classes = [permissions.AllowAny]
    
class BankViewSet(AdminManagedViewSet):
    queryset = Bank.objects.all()
    serializer_class = BankSerializer


class MerchantBankAccountViewSet(AdminManagedViewSet):
    queryset = MerchantBankAccount.objects.select_related(
        "merchant",
        "bank",
    )
    serializer_class = MerchantBankAccountSerializer


class GatewayBankAccountViewSet(AdminManagedViewSet):
    queryset = GatewayBankAccount.objects.select_related(
        "gateway",
        "bank",
    )
    serializer_class = GatewayBankAccountSerializer


class PaymentMethodViewSet(AdminManagedViewSet):
    queryset = PaymentMethod.objects.all()
    serializer_class = PaymentMethodSerializer


class CustomerOrderViewSet(AdminReadOnlyViewSet):
    queryset = (
        CustomerOrder.objects.select_related(
            "customer",
            "merchant",
        )
        .prefetch_related("items")
        .order_by("-created_at")
    )
    serializer_class = CustomerOrderSerializer


class OrderItemViewSet(AdminReadOnlyViewSet):
    queryset = OrderItem.objects.select_related("order")
    serializer_class = OrderItemSerializer


class PaymentViewSet(AdminReadOnlyViewSet):
    queryset = (
        Payment.objects.select_related(
            "order",
            "method",
        )
        .order_by("-created_at")
    )
    serializer_class = PaymentSerializer


class TransactionViewSet(AdminReadOnlyViewSet):
    queryset = (
        Transaction.objects.select_related(
            "payment",
            "bank",
        )
        .order_by("-transaction_date")
    )
    serializer_class = TransactionSerializer


class RefundViewSet(AdminReadOnlyViewSet):
    queryset = (
        Refund.objects.select_related("payment")
        .order_by("-created_at")
    )
    serializer_class = RefundSerializer


class FeeViewSet(AdminManagedViewSet):
    queryset = Fee.objects.all().order_by("-effective_date")
    serializer_class = FeeSerializer


class PayoutViewSet(AdminReadOnlyViewSet):
    queryset = (
        Payout.objects.select_related(
            "merchant",
            "merchant_account",
            "merchant_account__bank",
        )
        .order_by("-created_at")
    )
    serializer_class = PayoutSerializer


class SettlementViewSet(AdminReadOnlyViewSet):
    queryset = (
        Settlement.objects.select_related(
            "merchant_account",
            "merchant_account__merchant",
            "merchant_account__bank",
            "admin",
        )
        .order_by("-created_at")
    )
    serializer_class = SettlementSerializer


class CreatePaymentAPIView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request):
        serializer = PaymentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        payment = serializer.save()

        return Response(
            PaymentSerializer(payment).data,
            status=status.HTTP_201_CREATED,
        )


class HealthCheckAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({
            "status": "success",
            "message": "Payment Gateway Backend is running.",
        })


def create_customer_token(customer):
    data = {
        "customer_id": customer.id,
        "type": "customer",
    }

    return signing.dumps(
        data,
        salt="customer-auth",
    )



def create_customer_token(customer):

    data = {
        "customer_id": customer.id,
        "type": "customer",
    }

    return signing.dumps(
        data,
        salt="customer-auth",
    )


class CustomerSignupAPIView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        serializer = CustomerSignupSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        customer = serializer.save()

        token = create_customer_token(customer)

        return Response(
            {
                "message": "Account created successfully.",

                "token": token,

                "customer": {
                    "id": customer.id,
                    "name": customer.name,
                    "email": customer.email,
                    "phone": customer.phone,
                    "address": customer.address,
                    "username": customer.username,
                },
            },
            status=status.HTTP_201_CREATED,
        )


class CustomerLoginAPIView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        serializer = CustomerLoginSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        customer = serializer.validated_data[
            "customer"
        ]

        token = create_customer_token(customer)

        return Response(
            {
                "message": "Login successful.",

                "token": token,

                "customer": {
                    "id": customer.id,
                    "name": customer.name,
                    "email": customer.email,
                    "phone": customer.phone,
                    "address": customer.address,
                    "username": customer.username,
                },
            },
            status=status.HTTP_200_OK,
        )
    
