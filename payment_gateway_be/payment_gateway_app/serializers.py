from rest_framework import serializers
from django.db import models

# Create your models here.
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


class HashedPasswordSerializerMixin:
    """Accept a password for writes, but never return its stored hash."""
    password = serializers.CharField(
        write_only=True,
        min_length=12,
        required=False,
    )

    def create(self, validated_data):
        password = validated_data.pop("password", None)
        if not password:
            raise serializers.ValidationError(
                {"password": "A password is required."}
            )

        instance = super().create(validated_data)
        instance.set_password(password)
        instance.save(update_fields=["password_hash"])
        return instance

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        instance = super().update(instance, validated_data)

        if password:
            instance.set_password(password)
            instance.save(update_fields=["password_hash"])

        return instance


class GatewaySerializer(serializers.ModelSerializer):
    class Meta:
        model = Gateway
        fields = ["id", "name", "status", "created_at"]
        read_only_fields = ["id", "created_at"]


class GatewayAdminSerializer(
    HashedPasswordSerializerMixin,
    serializers.ModelSerializer,
):
    class Meta:
        model = GatewayAdmin
        fields = [
            "id", "gateway", "name", "email", "role",
            "status", "password", "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class MerchantSerializer(
    HashedPasswordSerializerMixin,
    serializers.ModelSerializer,
):
    class Meta:
        model = Merchant
        fields = [
            "id", "gateway", "shop_name", "owner_name", "business_name",
            "email", "address", "phone", "company_registration_no",
            "status", "password", "created_at",
        ]
        read_only_fields = ["id", "status", "created_at"]


class CustomerSerializer(
    HashedPasswordSerializerMixin,
    serializers.ModelSerializer,
):
    class Meta:
        model = Customer
        fields = [
            "id", "merchant", "name", "phone", "email",
            "username", "password", "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class BankSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bank
        fields = ["id", "bank_name", "created_at"]
        read_only_fields = ["id", "created_at"]


class MerchantBankAccountSerializer(serializers.ModelSerializer):
    # Accept for registration, but never return the full account number.
    account_number = serializers.CharField(write_only=True)
    account_number_masked = serializers.SerializerMethodField()

    class Meta:
        model = MerchantBankAccount
        fields = [
            "id", "merchant", "bank", "account_name",
            "account_number", "account_number_masked", "currency",
            "status", "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def get_account_number_masked(self, obj):
        return f"•••• {obj.account_number[-4:]}" if obj.account_number else ""


class GatewayBankAccountSerializer(serializers.ModelSerializer):
    account_number = serializers.CharField(write_only=True)
    account_number_masked = serializers.SerializerMethodField()

    class Meta:
        model = GatewayBankAccount
        fields = [
            "id", "gateway", "bank", "account_number",
            "account_number_masked", "currency", "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def get_account_number_masked(self, obj):
        return f"•••• {obj.account_number[-4:]}" if obj.account_number else ""


class PaymentMethodSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentMethod
        fields = ["id", "method_name", "status", "created_at"]
        read_only_fields = ["id", "created_at"]


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ["id", "item_name", "quantity", "unit_price", "sub_total"]
        read_only_fields = fields


class CustomerOrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = CustomerOrder
        fields = [
            "id", "customer", "merchant", "items", "total_amount",
            "currency", "order_status", "created_at",
        ]
        read_only_fields = fields


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = [
            "id", "order", "method", "amount", "currency",
            "payment_status", "settlement_payment", "confirmed_at",
            "provider_reference", "created_at",
        ]
        # Payment confirmation must come from your provider/server flow.
        read_only_fields = fields


class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = [
            "id", "payment", "bank", "transaction_type",
            "transaction_status", "transaction_date",
            "transaction_ref", "created_at",
        ]
        read_only_fields = fields


class RefundSerializer(serializers.ModelSerializer):
    class Meta:
        model = Refund
        fields = [
            "id", "payment", "refund_amount", "refund_text",
            "refund_status", "created_at",
        ]
        # Create/approve refunds through a permission-checked service or endpoint.
        read_only_fields = fields


class FeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Fee
        fields = [
            "id", "fee_type", "fee_rate", "effective_date",
            "is_active", "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class PayoutSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payout
        fields = [
            "id", "merchant", "merchant_account", "period_start",
            "period_end", "gross_amount", "deduction", "net_amount",
            "payout_status", "bank_ref", "paid_at", "created_at",
        ]
        # Generate payouts from reconciled records, not client-submitted totals.
        read_only_fields = fields


class SettlementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Settlement
        fields = [
            "id", "merchant_account", "admin", "total_order_count",
            "total_amount", "total_fee_amount", "payout_amount",
            "scheduled_date", "settlement_date", "settlement_status",
            "transferred_at", "created_at",
        ]
        # Settlement totals and transfer status are controlled by the backend.
        read_only_fields = fields


class PaymentCreateSerializer(serializers.Serializer):
    """Customer starts a payment; amount is loaded from the saved order."""
    order_id = serializers.IntegerField()
    method_id = serializers.IntegerField()
    idempotency_key = serializers.CharField(max_length=100)