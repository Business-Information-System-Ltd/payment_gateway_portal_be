from decimal import Decimal

from django.contrib.auth.hashers import check_password, make_password
from django.core.validators import MinValueValidator
from django.db import models


class PasswordMixin:
    """
    Password hashing for application-level user accounts.
    """

    def set_password(self, raw_password):
        self.password_hash = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.password_hash)


class Gateway(models.Model):
    STATUS_CHOICES = [
        ("active", "Active"),
        ("inactive", "Inactive"),
    ]

    name = models.CharField(
        max_length=150,
        unique=True,
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="active",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    def __str__(self):
        return self.name


class GatewayAdmin(PasswordMixin, models.Model):
    ROLE_CHOICES = [
        ("super_admin", "Super Admin"),
        ("admin", "Admin"),
        ("staff", "Staff"),
    ]

    STATUS_CHOICES = [
        ("active", "Active"),
        ("inactive", "Inactive"),
    ]

    gateway = models.ForeignKey(
        Gateway,
        on_delete=models.PROTECT,
        related_name="admins",
    )

    name = models.CharField(
        max_length=150,
    )

    email = models.EmailField(
        unique=True,
    )

    role = models.CharField(
        max_length=30,
        choices=ROLE_CHOICES,
        default="staff",
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="active",
    )

    password_hash = models.CharField(
        max_length=255,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    def __str__(self):
        return self.email


class Merchant(PasswordMixin, models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("active", "Active"),
        ("inactive", "Inactive"),
        ("suspended", "Suspended"),
    ]

    gateway = models.ForeignKey(
        Gateway,
        on_delete=models.PROTECT,
        related_name="merchants",
    )

    shop_name = models.CharField(
        max_length=200,
    )

    owner_name = models.CharField(
        max_length=150,
    )

    business_name = models.CharField(
        max_length=200,
    )

    email = models.EmailField(
        unique=True,
    )

    address = models.TextField()

    phone = models.CharField(
        max_length=30,
    )

    company_registration_no = models.CharField(
        max_length=100,
        unique=True,
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
    )

    password_hash = models.CharField(
        max_length=255,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    def __str__(self):
        return self.shop_name


class Customer(PasswordMixin, models.Model):
    merchant = models.ForeignKey(
        Merchant,
        on_delete=models.PROTECT,
        related_name="customers",
        null=True,
        blank=True,
    )

    name = models.CharField(
        max_length=150,
    )

    phone = models.CharField(
        max_length=30,
    )

    email = models.EmailField(
        unique=True,
    )

    username = models.CharField(
        max_length=100,
        unique=True,
    )

    address = models.TextField(
        blank=True,
        default="",
    )

    password_hash = models.CharField(
        max_length=255,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    def __str__(self):
        return self.username

class Bank(models.Model):
    bank_name = models.CharField(
        max_length=150,
        unique=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    def __str__(self):
        return self.bank_name



class MerchantBankAccount(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("verified", "Verified"),
        ("rejected", "Rejected"),
        ("inactive", "Inactive"),
    ]

    merchant = models.ForeignKey(
        Merchant,
        on_delete=models.PROTECT,
        related_name="bank_accounts",
    )

    bank = models.ForeignKey(
        Bank,
        on_delete=models.PROTECT,
        related_name="merchant_accounts",
    )

    account_name = models.CharField(max_length=150)

    account_number = models.CharField(max_length=100)

    # Encrypted bank credentials
    credential_encrypted = models.TextField()

    currency = models.CharField(
        max_length=10,
        default="MMK",
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.merchant.shop_name} - {self.bank.bank_name}"

class GatewayBankAccount(models.Model):
    gateway = models.ForeignKey(
        Gateway,
        on_delete=models.PROTECT,
        related_name="bank_accounts",
    )

    bank = models.ForeignKey(
        Bank,
        on_delete=models.PROTECT,
        related_name="gateway_accounts",
    )

    account_number = models.CharField(
        max_length=100,
    )

    currency = models.CharField(
        max_length=10,
        default="MMK",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    def __str__(self):
        return f"{self.gateway.name} - {self.bank.bank_name}"


class PaymentMethod(models.Model):
    STATUS_CHOICES = [
        ("active", "Active"),
        ("inactive", "Inactive"),
    ]

    method_name = models.CharField(
        max_length=100,
        unique=True,
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="active",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    def __str__(self):
        return self.method_name

class Product(models.Model):
    merchant = models.ForeignKey(
        Merchant,
        on_delete=models.CASCADE,
        related_name="products",
    )
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=15, decimal_places=2)
    currency = models.CharField(max_length=10, default="MMK")
    image_url = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class CustomerOrder(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("paid", "Paid"),
        ("cancelled", "Cancelled"),
        ("failed", "Failed"),
    ]

    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name="orders",
    )

    merchant = models.ForeignKey(
        Merchant,
        on_delete=models.PROTECT,
        related_name="orders",
    )

    total_amount = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.01"))
        ],
    )

    currency = models.CharField(
        max_length=10,
        default="MMK",
    )

    order_status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    def __str__(self):
        return f"Order #{self.id}"


class OrderItem(models.Model):
    order = models.ForeignKey(
        CustomerOrder,
        on_delete=models.CASCADE,
        related_name="items",
    )

    item_name = models.CharField(
        max_length=200,
    )

    quantity = models.PositiveIntegerField(
        validators=[
            MinValueValidator(1)
        ],
    )

    unit_price = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.01"))
        ],
    )

    sub_total = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.01"))
        ],
    )

    def save(self, *args, **kwargs):
        self.sub_total = self.unit_price * self.quantity
        super().save(*args, **kwargs)

    def __str__(self):
        return self.item_name


class Payment(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("processing", "Processing"),
        ("successful", "Successful"),
        ("failed", "Failed"),
        ("cancelled", "Cancelled"),
        ("refunded", "Refunded"),
    ]

    order = models.ForeignKey(
        CustomerOrder,
        on_delete=models.PROTECT,
        related_name="payments",
    )

    method = models.ForeignKey(
        PaymentMethod,
        on_delete=models.PROTECT,
        related_name="payments",
    )

    amount = models.DecimalField(
        max_digits=15,
        decimal_places=2,
    )

    currency = models.CharField(
        max_length=10,
        default="MMK",
    )

    payment_status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
    )

    settlement_payment = models.BooleanField(
        default=False,
    )

    confirmed_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    provider_reference = models.CharField(
        max_length=200,
        blank=True,
        null=True,
    )

    idempotency_key = models.CharField(
        max_length=100,
        unique=True,
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    def __str__(self):
        return f"Payment #{self.id}"


class Transaction(models.Model):
    TYPE_CHOICES = [
        ("payment", "Payment"),
        ("refund", "Refund"),
        ("transfer", "Transfer"),
    ]

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("successful", "Successful"),
        ("failed", "Failed"),
    ]

    payment = models.ForeignKey(
        Payment,
        on_delete=models.PROTECT,
        related_name="transactions",
    )

    bank = models.ForeignKey(
        Bank,
        on_delete=models.PROTECT,
        related_name="transactions",
    )

    transaction_type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        default="payment",
    )

    transaction_status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
    )

    transaction_date = models.DateTimeField()

    transaction_ref = models.CharField(
        max_length=200,
        unique=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    def __str__(self):
        return self.transaction_ref


class Refund(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
        ("completed", "Completed"),
    ]

    payment = models.ForeignKey(
        Payment,
        on_delete=models.PROTECT,
        related_name="refunds",
    )

    refund_amount = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.01"))
        ],
    )

    refund_text = models.TextField(
        blank=True,
    )

    refund_status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    def __str__(self):
        return f"Refund #{self.id}"


class Fee(models.Model):
    TYPE_CHOICES = [
        ("percentage", "Percentage"),
        ("fixed", "Fixed"),
    ]

    fee_type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
    )

    fee_rate = models.DecimalField(
        max_digits=10,
        decimal_places=4,
    )

    effective_date = models.DateField()

    is_active = models.BooleanField(
        default=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    def __str__(self):
        return f"{self.fee_type} - {self.fee_rate}"


class Payout(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("processing", "Processing"),
        ("paid", "Paid"),
        ("failed", "Failed"),
    ]

    merchant = models.ForeignKey(
        Merchant,
        on_delete=models.PROTECT,
        related_name="payouts",
    )

    merchant_account = models.ForeignKey(
        MerchantBankAccount,
        on_delete=models.PROTECT,
        related_name="payouts",
    )

    period_start = models.DateField()

    period_end = models.DateField()

    gross_amount = models.DecimalField(
        max_digits=15,
        decimal_places=2,
    )

    deduction = models.DecimalField(
        max_digits=15,
        decimal_places=2,
    )

    net_amount = models.DecimalField(
        max_digits=15,
        decimal_places=2,
    )

    payout_status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
    )

    bank_ref = models.CharField(
        max_length=200,
        blank=True,
    )

    paid_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    def __str__(self):
        return f"Payout #{self.id}"


class Settlement(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("scheduled", "Scheduled"),
        ("processing", "Processing"),
        ("completed", "Completed"),
        ("failed", "Failed"),
    ]

    merchant_account = models.ForeignKey(
        MerchantBankAccount,
        on_delete=models.PROTECT,
        related_name="settlements",
    )

    admin = models.ForeignKey(
        GatewayAdmin,
        on_delete=models.PROTECT,
        related_name="settlements",
        null=True,
        blank=True,
    )

    total_order_count = models.PositiveIntegerField(
        default=0,
    )

    total_amount = models.DecimalField(
        max_digits=15,
        decimal_places=2,
    )

    total_fee_amount = models.DecimalField(
        max_digits=15,
        decimal_places=2,
    )

    payout_amount = models.DecimalField(
        max_digits=15,
        decimal_places=2,
    )

    scheduled_date = models.DateField(
        null=True,
        blank=True,
    )

    settlement_date = models.DateField(
        null=True,
        blank=True,
    )

    settlement_status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
    )

    transferred_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    def __str__(self):
        return f"Settlement #{self.id}"



class Product(models.Model):
    merchant = models.ForeignKey(
        Merchant,
        on_delete=models.PROTECT,
        related_name="products",
    )

    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    price = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    currency = models.CharField(max_length=10, default="MMK")
    image_url = models.URLField(blank=True)

    stock_quantity = models.PositiveIntegerField(default=0)

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

class Cart(models.Model):
    customer = models.OneToOneField(
        Customer,
        on_delete=models.CASCADE,
        related_name="cart",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    def __str__(self):
        return f"Cart for customer #{self.customer_id}"


class CartItem(models.Model):
    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name="items",
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="cart_items",
    )

    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["cart", "product"],
                name="unique_product_per_cart",
            ),
        ]

    def __str__(self):
        return f"{self.product.name} × {self.quantity}"