
from rest_framework import serializers
from django.db import transaction
from decimal import Decimal

from rest_framework import serializers
from .models import GatewayAdmin


from rest_framework import serializers
from .models import Merchant

from rest_framework import serializers
from .models import MerchantBankAccount
from .encryption import encrypt_credential
from rest_framework import serializers
from .models import Fee


from .models import (
    Bank, Customer, CustomerOrder, Fee, Gateway,
    GatewayAdmin, GatewayBankAccount, Merchant,
    MerchantBankAccount, OrderItem, Payment,
    PaymentMethod, Payout, Refund, Settlement, Transaction
)


class HashedPasswordSerializerMixin(serializers.Serializer):
    password = serializers.CharField(
        write_only=True,
        min_length=12,
        required=True
    )

    def create(self, validated_data):
        password = validated_data.pop("password")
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

        fields = [
            "id",
            "name",
            "status",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
        ]

    def validate_name(self, value):
        return value.strip()

    def validate_status(self, value):
        allowed_status = ["active", "inactive"]

        if value not in allowed_status:
            raise serializers.ValidationError(
                "Status must be active or inactive."
            )

        return value



class GatewayAdminSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        required=False,
        min_length=8
    )

    class Meta:
        model = GatewayAdmin

        fields = [
            "id",
            "gateway",
            "name",
            "email",
            "role",
            "status",
            "password",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
        ]

    def create(self, validated_data):
        password = validated_data.pop("password", None)

        if not password:
            raise serializers.ValidationError({
                "password": "Password is required."
            })

        admin = GatewayAdmin(**validated_data)

        # Hash password before saving
        admin.set_password(password)

        admin.save()

        return admin

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)

        # Update other fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        # Update password only if provided
        if password:
            instance.set_password(password)

        instance.save()

        return instance


class MerchantSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        required=False,
        min_length=8
    )

    class Meta:
        model = Merchant

        fields = [
            "id",
            "gateway",
            "shop_name",
            "owner_name",
            "business_name",
            "email",
            "address",
            "phone",
            "company_registration_no",
            "status",
            "password",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
        ]

    def create(self, validated_data):
        password = validated_data.pop("password", None)

        if not password:
            raise serializers.ValidationError({
                "password": "Password is required."
            })

        merchant = Merchant(**validated_data)
        merchant.set_password(password)
        merchant.save()

        return merchant

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if password:
            instance.set_password(password)

        instance.save()

        return instance
class CustomerSerializer(
    HashedPasswordSerializerMixin,
    serializers.ModelSerializer
):
    class Meta:
        model = Customer
        fields = [
            "id",  "name", "phone",
            "email", "password", "created_at"
        ]
        read_only_fields = ["id", "created_at"]


class BankSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bank
        fields = ["id", "bank_name", "created_at"]
        read_only_fields = ["id", "created_at"]

class MerchantBankAccountSerializer(serializers.ModelSerializer):

    account_number = serializers.CharField(write_only=True)

    credential = serializers.CharField(
        write_only=True,
        required=True
    )

    account_number_masked = serializers.SerializerMethodField()

    class Meta:
        model = MerchantBankAccount

        fields = [
            "id",
            "merchant",
            "bank",
            "account_name",
            "account_number",
            "account_number_masked",
            "credential",
            "currency",
            "status",
            "created_at",
        ]

        read_only_fields = ["id", "created_at"]

    def create(self, validated_data):

        credential = validated_data.pop("credential")

        # Encrypt credential before saving
        validated_data["credential_encrypted"] = encrypt_credential(
            credential
        )

        return MerchantBankAccount.objects.create(
            **validated_data
        )

    def get_account_number_masked(self, obj):
        return (
            f"•••• {obj.account_number[-4:]}"
            if obj.account_number else ""
        )
class GatewayBankAccountSerializer(serializers.ModelSerializer):
    account_number = serializers.CharField(write_only=True)
    account_number_masked = serializers.SerializerMethodField()

    class Meta:
        model = GatewayBankAccount
        fields = [
            "id", "gateway", "bank", "account_number",
            "account_number_masked", "currency", "created_at"
        ]
        read_only_fields = ["id", "created_at"]

    def get_account_number_masked(self, obj):
        return (
            f"•••• {obj.account_number[-4:]}"
            if obj.account_number else ""
        )


class PaymentMethodSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentMethod
        fields = ["id", "method_name", "status", "created_at"]
        read_only_fields = ["id", "created_at"]


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = [
            "id", "item_name", "quantity",
            "unit_price", "sub_total"
        ]
        read_only_fields = ["id", "sub_total"]


class CustomerOrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = CustomerOrder
        fields = [
            "id", "customer", "merchant", "items",
            "total_amount", "currency",
            "order_status", "created_at"
        ]
        read_only_fields = fields


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = [
            "id", "order", "method", "amount",
            "currency", "payment_status",
            "settlement_payment", "confirmed_at",
            "provider_reference", "created_at"
        ]
        read_only_fields = fields


class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = [
            "id", "payment", "bank",
            "transaction_type", "transaction_status",
            "transaction_date", "transaction_ref",
            "created_at"
        ]
        read_only_fields = fields


class RefundSerializer(serializers.ModelSerializer):
    class Meta:
        model = Refund
        fields = [
            "id", "payment", "refund_amount",
            "refund_text", "refund_status", "created_at"
        ]
        read_only_fields = fields


class FeeSerializer(serializers.ModelSerializer):
    effective_date = serializers.SerializerMethodField()

    class Meta:
        model = Fee
        fields = [
            "id",
            "fee_type",
            "fee_rate",
            "effective_date",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def get_effective_date(self, obj):
        if obj.effective_date:
            return obj.effective_date.date()
        return None

    def validate_fee_rate(self, value):
        if value < 0:
            raise serializers.ValidationError(
                "Fee rate cannot be negative."
            )

        if (
            self.initial_data.get("fee_type") == "percentage"
            and value > 100
        ):
            raise serializers.ValidationError(
                "Percentage fee cannot exceed 100."
            )

        return value

class PayoutSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payout
        fields = [
            "id", "merchant", "merchant_account",
            "period_start", "period_end",
            "gross_amount", "deduction", "net_amount",
            "payout_status", "bank_ref", "paid_at", "created_at"
        ]
        read_only_fields = fields


class SettlementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Settlement
        fields = [
            "id", "merchant_account", "admin",
            "total_order_count", "total_amount",
            "total_fee_amount", "payout_amount",
            "scheduled_date", "settlement_date",
            "settlement_status", "transferred_at",
            "created_at"
        ]
        read_only_fields = fields


class PaymentCreateSerializer(serializers.Serializer):
    order_id = serializers.IntegerField()
    method_id = serializers.IntegerField()
    idempotency_key = serializers.CharField(max_length=100)

    def validate(self, attrs):
        try:
            order = CustomerOrder.objects.get(
                id=attrs["order_id"]
            )
        except CustomerOrder.DoesNotExist:
            raise serializers.ValidationError({
                "order_id": "Order does not exist."
            })

        try:
            method = PaymentMethod.objects.get(
                id=attrs["method_id"],
                status="active"
            )
        except PaymentMethod.DoesNotExist:
            raise serializers.ValidationError({
                "method_id": "Payment method is unavailable."
            })

        if order.order_status != "pending":
            raise serializers.ValidationError({
                "order_id": "This order cannot be paid."
            })

        attrs["order"] = order
        attrs["method"] = method

        return attrs

    @transaction.atomic
    def create(self, validated_data):
        order = CustomerOrder.objects.select_for_update().get(
            pk=validated_data["order"].pk
        )

        existing = Payment.objects.filter(
            idempotency_key=validated_data["idempotency_key"]
        ).first()

        if existing:
            if (
                existing.order_id != order.id
                or existing.method_id != validated_data["method"].id
            ):
                raise serializers.ValidationError({
                    "idempotency_key": "Key already used for another request."
                })
            return existing

        if order.order_status != "pending":
            raise serializers.ValidationError({
                "order": "Order is no longer payable."
            })

        return Payment.objects.create(
            order=order,
            method=validated_data["method"],
            amount=order.total_amount,
            currency=order.currency,
            idempotency_key=validated_data["idempotency_key"],
            payment_status="pending"
        )
