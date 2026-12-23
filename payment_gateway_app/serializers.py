from decimal import Decimal
from django.contrib.auth.hashers import make_password, check_password
from django.db import transaction

from rest_framework import serializers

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
    Cart,
      CartItem,
        Product,
)

from .encryption import encrypt_credential


# ============================================================
# PASSWORD MIXIN
# ============================================================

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

        instance = super().update(
            instance,
            validated_data
        )

        if password:
            instance.set_password(password)
            instance.save(update_fields=["password_hash"])

        return instance


# ============================================================
# GATEWAY
# ============================================================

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

        allowed_status = [
            "active",
            "inactive",
        ]

        if value not in allowed_status:
            raise serializers.ValidationError(
                "Status must be active or inactive."
            )

        return value


# ============================================================
# GATEWAY ADMIN
# ============================================================

class GatewayAdminSerializer(serializers.ModelSerializer):
    class Meta:
        model = GatewayAdmin
        fields = [
            "id",
            "gateway",
            "name",
            "email",
            "role",
            "status",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class AdminWriteSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        required=False,
        trim_whitespace=False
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
        ]

    def create(self, validated_data):
        password = validated_data.pop("password", None)

        if not password:
            raise serializers.ValidationError({
                "password": "Password is required."
            })

        validated_data["password_hash"] = make_password(password)

        return GatewayAdmin.objects.create(**validated_data)

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if password:
            instance.password_hash = make_password(password)

        instance.save()
        return instance


class AdminLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(
        write_only=True,
        trim_whitespace=False
    )

    def validate(self, attrs):
        email = attrs.get("email")
        password = attrs.get("password")

        try:
            admin = GatewayAdmin.objects.get(email__iexact=email)
        except GatewayAdmin.DoesNotExist:
            raise serializers.ValidationError({
                "email": "Invalid email or password."
            })

        if admin.status != "active":
            raise serializers.ValidationError({
                "status": "Your account is inactive."
            })

        if not check_password(password, admin.password_hash):
            raise serializers.ValidationError({
                "email": "Invalid email or password."
            })

        attrs["admin"] = admin

        return attrs
# ============================================================
# MERCHANT
# ============================================================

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

        password = validated_data.pop(
            "password",
            None
        )

        if not password:
            raise serializers.ValidationError({
                "password": "Password is required."
            })

        merchant = Merchant(
            **validated_data
        )

        merchant.set_password(password)
        merchant.save()

        return merchant

    def update(self, instance, validated_data):

        password = validated_data.pop(
            "password",
            None
        )

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if password:
            instance.set_password(password)

        instance.save()

        return instance




# ============================================================
# MERCHANT REGISTRATION
# ============================================================

class MerchantRegistrationSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        required=True,
        min_length=8,
        trim_whitespace=False,
    )

    status = serializers.CharField(read_only=True)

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
            "status",
            "created_at",
        ]

    def validate_gateway(self, value):
        if value.status != "active":
            raise serializers.ValidationError(
                "This gateway is currently inactive."
            )
        return value

    def validate_shop_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError(
                "Shop name is required."
            )
        return value

    def validate_owner_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError(
                "Owner name is required."
            )
        return value

    def validate_business_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError(
                "Business name is required."
            )
        return value

    def validate_email(self, value):
        return value.strip().lower()

    def validate_address(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError(
                "Address is required."
            )
        return value

    def validate_phone(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError(
                "Phone number is required."
            )
        return value

    def validate_company_registration_no(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError(
                "Company registration number is required."
            )
        return value

    def create(self, validated_data):
        password = validated_data.pop("password")

        # Never accept a public status value.
        merchant = Merchant(
            **validated_data,
            status="pending",
        )

        merchant.set_password(password)
        merchant.save()

        return merchant


# ============================================================
# CUSTOMER
# ============================================================

class CustomerSerializer(
    HashedPasswordSerializerMixin,
    serializers.ModelSerializer
):

    class Meta:
        model = Customer

        fields = [
            "id",
            "merchant",
            "name",
            "phone",
            "email",
            "username",
            "password",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
        ]




# ============================================================
# CUSTOMER SIGN UP
# ============================================================

class CustomerSignupSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        min_length=8,
        required=True
    )

    confirm_password = serializers.CharField(
        write_only=True,
        required=True
    )

    class Meta:
        model = Customer

        fields = [
            "name",
            "email",
            "phone",
            "address",
            "password",
            "confirm_password",
        ]

    def validate_name(self, value):

        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Name is required."
            )

        return value

    def validate_email(self, value):

        value = value.strip().lower()

        if Customer.objects.filter(
            email=value
        ).exists():

            raise serializers.ValidationError(
                "An account with this email already exists."
            )

        return value

    def validate_phone(self, value):

        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Phone number is required."
            )

        return value

    def validate_address(self, value):

        return value.strip()

    def validate(self, attrs):

        password = attrs.get("password")
        confirm_password = attrs.get(
            "confirm_password"
        )

        if password != confirm_password:

            raise serializers.ValidationError({
                "confirm_password":
                    "Passwords do not match."
            })

        return attrs

    def create(self, validated_data):

        validated_data.pop(
            "confirm_password"
        )

        name = validated_data["name"].strip()

        email = validated_data["email"].strip().lower()

        phone = validated_data["phone"].strip()

        address = validated_data.get(
            "address",
            ""
        ).strip()

        # ==========================================
        # GET DEFAULT MERCHANT (MERCHANT ID = 1)
        # ==========================================

        try:
            merchant = Merchant.objects.get(id=1)

        except Merchant.DoesNotExist:
            raise serializers.ValidationError({
                "merchant":
                    "Default Merchant (ID 1) does not exist."
            })

        # ==========================================
        # GENERATE USERNAME FROM EMAIL
        # ==========================================

        username = email.split("@")[0]

        original_username = username
        counter = 1

        while Customer.objects.filter(
            username=username
        ).exists():

            username = (
                f"{original_username}{counter}"
            )

            counter += 1

        # ==========================================
        # CREATE CUSTOMER
        # ==========================================

        customer = Customer(
            merchant=merchant,
            name=name,
            email=email,
            phone=phone,
            address=address,
            username=username,
        )

        # Hash password
        customer.set_password(
            validated_data["password"]
        )

        customer.save()

        return customer



# ============================================================
# CUSTOMER LOGIN
# ============================================================

class CustomerLoginSerializer(serializers.Serializer):

    email = serializers.EmailField(
        required=True
    )

    password = serializers.CharField(
        write_only=True,
        required=True
    )

    def validate(self, attrs):

        email = attrs["email"].strip().lower()

        password = attrs["password"]

        try:

            customer = Customer.objects.get(
                email=email
            )

        except Customer.DoesNotExist:

            raise serializers.ValidationError({
                "email":
                    "Invalid email or password."
            })

        if not customer.check_password(
            password
        ):

            raise serializers.ValidationError({
                "email":
                    "Invalid email or password."
            })

        attrs["customer"] = customer

        return attrs


# ============================================================
# BANK
# ============================================================

class BankSerializer(serializers.ModelSerializer):

    class Meta:
        model = Bank

        fields = [
            "id",
            "bank_name",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
        ]


# ============================================================
# MERCHANT BANK ACCOUNT
# ============================================================

class MerchantBankAccountSerializer(
    serializers.ModelSerializer
):

    account_number = serializers.CharField(
        write_only=True
    )

    credential = serializers.CharField(
        write_only=True,
        required=True
    )

    account_number_masked = (
        serializers.SerializerMethodField()
    )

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

        read_only_fields = [
            "id",
            "created_at",
        ]

    def create(self, validated_data):

        credential = validated_data.pop(
            "credential"
        )

        validated_data[
            "credential_encrypted"
        ] = encrypt_credential(
            credential
        )

        return MerchantBankAccount.objects.create(
            **validated_data
        )

    def get_account_number_masked(
        self,
        obj
    ):

        if obj.account_number:
            return (
                f"•••• "
                f"{obj.account_number[-4:]}"
            )

        return ""


# ============================================================
# GATEWAY BANK ACCOUNT
# ============================================================

class GatewayBankAccountSerializer(
    serializers.ModelSerializer
):

    account_number = serializers.CharField(
        write_only=True
    )

    account_number_masked = (
        serializers.SerializerMethodField()
    )

    class Meta:
        model = GatewayBankAccount

        fields = [
            "id",
            "gateway",
            "bank",
            "account_number",
            "account_number_masked",
            "currency",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
        ]

    def get_account_number_masked(
        self,
        obj
    ):

        if obj.account_number:
            return (
                f"•••• "
                f"{obj.account_number[-4:]}"
            )

        return ""


# ============================================================
# PAYMENT METHOD
# ============================================================

class PaymentMethodSerializer(
    serializers.ModelSerializer
):

    class Meta:
        model = PaymentMethod

        fields = [
            "id",
            "method_name",
            "status",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
        ]


# ============================================================
# ORDER ITEM
# ============================================================

class OrderItemSerializer(
    serializers.ModelSerializer
):

    class Meta:
        model = OrderItem

        fields = [
            "id",
            "item_name",
            "quantity",
            "unit_price",
            "sub_total",
        ]

        read_only_fields = [
            "id",
            "sub_total",
        ]

class OrderItemCreateSerializer(serializers.ModelSerializer):

    class Meta:
        model = OrderItem

        fields = [
            "item_name",
            "quantity",
            "unit_price",
        ]
# ============================================================
# CUSTOMER ORDER
# ============================================================

class CustomerOrderSerializer(
    serializers.ModelSerializer
):

    items = OrderItemSerializer(
        many=True,
        read_only=True
    )
    customer_name = serializers.CharField(
    source="customer.name",
    read_only=True,
)

    class Meta:
        model = CustomerOrder

        fields = [
            "id",
            "customer",
            "customer_name",
            "merchant",
            "items",
            "total_amount",
            "currency",
            "order_status",
            "created_at",
        ]

        read_only_fields = fields

class CustomerOrderCreateSerializer(serializers.ModelSerializer):
    items = OrderItemCreateSerializer(many=True)

    class Meta:
        model = CustomerOrder
        fields = [
            "id",
            "customer",
            "merchant",
            "items",
            "total_amount",
            "currency",
            "order_status",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "customer",
            "total_amount",
            "order_status",
            "created_at",
        ]

    def validate(self, attrs):
        request = self.context["request"]

        if request.user.role != "customer":
            raise serializers.ValidationError(
                "Only customers can create orders."
            )

        merchant = attrs["merchant"]

        if merchant.status != "active":
            raise serializers.ValidationError({
                "merchant": "Merchant is not active."
            })

        if not attrs.get("items"):
            raise serializers.ValidationError({
                "items": "At least one item is required."
            })

        return attrs

    @transaction.atomic
    def create(self, validated_data):
        items_data = validated_data.pop("items")

        customer = self.context["request"].user.account

        total_amount = sum(
            (
                item["unit_price"] * item["quantity"]
                for item in items_data
            ),
            Decimal("0.00")
        )

        order = CustomerOrder.objects.create(
            customer=customer,
            merchant=validated_data["merchant"],
            total_amount=total_amount,
            currency=validated_data.get("currency", "MMK"),
            order_status="pending",
        )

        for item_data in items_data:
            OrderItem.objects.create(
                order=order,
                **item_data
            )

        return order


# ============================================================
# PAYMENT
# ============================================================

class PaymentSerializer(
    serializers.ModelSerializer
):

    class Meta:
        model = Payment

        fields = [
            "id",
            "order",
            "method",
            "amount",
            "currency",
            "payment_status",
            "settlement_payment",
            "confirmed_at",
            "provider_reference",
            "created_at",
        ]

        read_only_fields = fields


# ============================================================
# TRANSACTION
# ============================================================

class TransactionSerializer(
    serializers.ModelSerializer
):

    class Meta:
        model = Transaction

        fields = [
            "id",
            "payment",
            "bank",
            "transaction_type",
            "transaction_status",
            "transaction_date",
            "transaction_ref",
            "created_at",
        ]

        read_only_fields = fields


# ============================================================
# REFUND
# ============================================================

class RefundSerializer(
    serializers.ModelSerializer
):

    class Meta:
        model = Refund

        fields = [
            "id",
            "payment",
            "refund_amount",
            "refund_text",
            "refund_status",
            "created_at",
        ]

        read_only_fields = fields


# ============================================================
# FEE
# ============================================================

class FeeSerializer(
    serializers.ModelSerializer
):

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

        read_only_fields = [
            "id",
            "created_at",
        ]

    def get_effective_date(
        self,
        obj
    ):

        if obj.effective_date:

            if hasattr(
                obj.effective_date,
                "date"
            ):
                return obj.effective_date.date()

            return obj.effective_date

        return None

    def validate_fee_rate(self, value):

        if value < 0:
            raise serializers.ValidationError(
                "Fee rate cannot be negative."
            )

        if (
            self.initial_data.get(
                "fee_type"
            ) == "percentage"
            and value > 100
        ):

            raise serializers.ValidationError(
                "Percentage fee cannot exceed 100."
            )

        return value


# ============================================================
# PAYOUT
# ============================================================

class PayoutSerializer(
    serializers.ModelSerializer
):

    class Meta:
        model = Payout

        fields = [
            "id",
            "merchant",
            "merchant_account",
            "period_start",
            "period_end",
            "gross_amount",
            "deduction",
            "net_amount",
            "payout_status",
            "bank_ref",
            "paid_at",
            "created_at",
        ]

        read_only_fields = fields


# ============================================================
# SETTLEMENT
# ============================================================

class SettlementSerializer(
    serializers.ModelSerializer
):

    class Meta:
        model = Settlement

        fields = [
            "id",
            "merchant_account",
            "admin",
            "total_order_count",
            "total_amount",
            "total_fee_amount",
            "payout_amount",
            "scheduled_date",
            "settlement_date",
            "settlement_status",
            "transferred_at",
            "created_at",
        ]

        read_only_fields = fields


# ============================================================
# CREATE PAYMENT
# ============================================================

class PaymentCreateSerializer(
    serializers.Serializer
):

    order_id = serializers.IntegerField()

    method_id = serializers.IntegerField()

    idempotency_key = serializers.CharField(
        max_length=100
    )

    def validate(self, attrs):

        try:

            order = CustomerOrder.objects.get(
                id=attrs["order_id"]
            )

        except CustomerOrder.DoesNotExist:

            raise serializers.ValidationError({
                "order_id":
                    "Order does not exist."
            })

        try:

            method = PaymentMethod.objects.get(
                id=attrs["method_id"],
                status="active"
            )

        except PaymentMethod.DoesNotExist:

            raise serializers.ValidationError({
                "method_id":
                    "Payment method is unavailable."
            })

        if order.order_status != "pending":

            raise serializers.ValidationError({
                "order_id":
                    "This order cannot be paid."
            })

        attrs["order"] = order
        attrs["method"] = method

        return attrs

    @transaction.atomic
    def create(self, validated_data):

        order = (
            CustomerOrder.objects
            .select_for_update()
            .get(
                pk=validated_data[
                    "order"
                ].pk
            )
        )

        existing = Payment.objects.filter(
            idempotency_key=(
                validated_data[
                    "idempotency_key"
                ]
            )
        ).first()

        if existing:

            if (
                existing.order_id
                != order.id
                or existing.method_id
                != validated_data[
                    "method"
                ].id
            ):

                raise serializers.ValidationError({
                    "idempotency_key":
                        "Key already used for another request."
                })

            return existing

        if order.order_status != "pending":

            raise serializers.ValidationError({
                "order":
                    "Order is no longer payable."
            })

        return Payment.objects.create(
            order=order,
            method=validated_data[
                "method"
            ],
            amount=order.total_amount,
            currency=order.currency,
            idempotency_key=(
                validated_data[
                    "idempotency_key"
                ]
            ),
            payment_status="pending"
        )

class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            "id",
            "merchant",
            "name",
            "description",
            "price",
            "currency",
            "image_url",
             "stock_quantity",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "merchant",
            "created_at",
            "updated_at",
        ]


class CartItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(
        source="product.name",
        read_only=True,
    )
    unit_price = serializers.DecimalField(
        source="product.price",
        max_digits=15,
        decimal_places=2,
        read_only=True,
    )
    currency = serializers.CharField(
        source="product.currency",
        read_only=True,
    )
    line_total = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = [
            "id",
            "product",
            "product_name",
            "quantity",
            "unit_price",
            "currency",
            "line_total",
        ]
        read_only_fields = [
            "id",
            "product_name",
            "unit_price",
            "currency",
            "line_total",
        ]

    def get_line_total(self, cart_item):
        return cart_item.product.price * cart_item.quantity


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total_amount = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = [
            "id",
            "customer",
            "items",
            "total_amount",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields

    def get_total_amount(self, cart):
        return sum(
            (
                item.product.price * item.quantity
                for item in cart.items.all()
            ),
            Decimal("0.00"),
        )


class CartItemAddSerializer(serializers.Serializer):
    product_id = serializers.IntegerField(min_value=1)
    quantity = serializers.IntegerField(min_value=1, default=1)


class CartItemQuantitySerializer(serializers.Serializer):
    quantity = serializers.IntegerField(min_value=1)


# ============================================================
# CUSTOMER PROFILE UPDATE
# ============================================================

class CustomerProfileUpdateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Customer

        fields = [
            "id",
            "name",
            "email",
            "phone",
            "username",
            "address",
        ]

        read_only_fields = [
            "id",
            "email",
            "username",
        ]

    def validate_name(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Name is required."
            )

        return value

    def validate_phone(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Phone number is required."
            )

        return value

    def validate_address(self, value):
        return value.strip()
