from decimal import Decimal
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from django.contrib.auth.hashers import make_password, check_password


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(default=timezone.now, editable=False)

    class Meta:
        abstract = True


class Gateway(TimeStampedModel):
    name = models.CharField(max_length=120, unique=True)
    status = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class GatewayAdmin(TimeStampedModel):
    gateway = models.ForeignKey(Gateway, on_delete=models.PROTECT,
                                related_name="admins")
    name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=40, default="admin")
    status = models.BooleanField(default=True)
    password_hash = models.CharField(max_length=128)

    def set_password(self, raw_password):
        self.password_hash = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.password_hash)

    def __str__(self):
        return self.email


class Merchant(TimeStampedModel):
    gateway = models.ForeignKey(Gateway, on_delete=models.PROTECT,
                                related_name="merchants")
    shop_name = models.CharField(max_length=150)
    owner_name = models.CharField(max_length=150)
    business_name = models.CharField(max_length=180)
    email = models.EmailField(unique=True)
    address = models.TextField()
    phone = models.CharField(max_length=30)
    company_registration_no = models.CharField(max_length=100, blank=True)
    password_hash = models.CharField(max_length=128)
    status = models.BooleanField(default=False)  # Admin approval required

    def set_password(self, raw_password):
        self.password_hash = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.password_hash)

    def __str__(self):
        return self.shop_name


class Customer(TimeStampedModel):
    merchant = models.ForeignKey(Merchant, on_delete=models.PROTECT,
                                 related_name="customers")
    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=30)
    email = models.EmailField()
    username = models.CharField(max_length=100, unique=True)
    password_hash = models.CharField(max_length=128)

    def set_password(self, raw_password):
        self.password_hash = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.password_hash)

    def __str__(self):
        return self.username


class Bank(TimeStampedModel):
    bank_name = models.CharField(max_length=150, unique=True)

    def __str__(self):
        return self.bank_name


class MerchantBankAccount(TimeStampedModel):
    merchant = models.ForeignKey(Merchant, on_delete=models.PROTECT,
                                 related_name="bank_accounts")
    bank = models.ForeignKey(Bank, on_delete=models.PROTECT,
                             related_name="merchant_accounts")
    account_name = models.CharField(max_length=150)
    account_number = models.CharField(max_length=80)
    currency = models.CharField(max_length=3, default="MMK")
    # Store an encrypted credential/token in production, never a raw PIN/password.
    credential_encrypted = models.TextField(blank=True)
    status = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["bank", "account_number"],
                                    name="uniq_merchant_bank_account")
        ]

    def __str__(self):
        return f"{self.bank} - {self.account_name}"


class GatewayBankAccount(TimeStampedModel):
    gateway = models.ForeignKey(Gateway, on_delete=models.PROTECT,
                                related_name="bank_accounts")
    bank = models.ForeignKey(Bank, on_delete=models.PROTECT,
                             related_name="gateway_accounts")
    account_number = models.CharField(max_length=80)
    currency = models.CharField(max_length=3, default="MMK")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["bank", "account_number"],
                                    name="uniq_gateway_bank_account")
        ]

    def __str__(self):
        return f"{self.bank} - {self.account_number}"


class PaymentMethod(TimeStampedModel):
    method_name = models.CharField(max_length=100, unique=True)
    status = models.BooleanField(default=True)

    def __str__(self):
        return self.method_name


class CustomerOrder(TimeStampedModel):
    class Status(models.TextChoices):
        CREATED = "created", "Created"
        PENDING = "pending", "Pending"
        PAID = "paid", "Paid"
        FAILED = "failed", "Failed"
        CANCELLED = "cancelled", "Cancelled"
        REFUNDED = "refunded", "Refunded"

    customer = models.ForeignKey(Customer, on_delete=models.PROTECT,
                                 related_name="orders")
    merchant = models.ForeignKey(Merchant, on_delete=models.PROTECT,
                                 related_name="orders")
    total_amount = models.DecimalField(max_digits=14, decimal_places=2,
                                       validators=[MinValueValidator(Decimal("0.01"))])
    currency = models.CharField(max_length=3, default="MMK")
    order_status = models.CharField(max_length=20, choices=Status.choices,
                                    default=Status.CREATED)

    def __str__(self):
        return f"Order #{self.pk}"


class OrderItem(models.Model):
    order = models.ForeignKey(CustomerOrder, on_delete=models.CASCADE,
                              related_name="items")
    item_name = models.CharField(max_length=180)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(max_digits=14, decimal_places=2,
                                     validators=[MinValueValidator(Decimal("0.00"))])
    sub_total = models.DecimalField(max_digits=14, decimal_places=2,
                                    editable=False)

    def save(self, *args, **kwargs):
        self.sub_total = self.unit_price * self.quantity
        super().save(*args, **kwargs)

    def __str__(self):
        return self.item_name


class Payment(TimeStampedModel):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        SUCCESS = "success", "Success"
        FAILED = "failed", "Failed"
        CANCELLED = "cancelled", "Cancelled"
        REFUNDED = "refunded", "Refunded"
        PARTIALLY_REFUNDED = "partially_refunded", "Partially refunded"

    order = models.ForeignKey(CustomerOrder, on_delete=models.PROTECT,
                              related_name="payments")
    method = models.ForeignKey(PaymentMethod, on_delete=models.PROTECT,
                               related_name="payments")
    amount = models.DecimalField(max_digits=14, decimal_places=2,
                                 validators=[MinValueValidator(Decimal("0.01"))])
    currency = models.CharField(max_length=3, default="MMK")
    payment_status = models.CharField(max_length=24, choices=Status.choices,
                                      default=Status.PENDING)
    settlement_payment = models.DecimalField(max_digits=14, decimal_places=2,
                                              default=Decimal("0.00"))
    confirmed_at = models.DateTimeField(null=True, blank=True)
    provider_reference = models.CharField(max_length=150, blank=True, db_index=True)
    idempotency_key = models.CharField(max_length=100, unique=True, null=True,
                                       blank=True)

    def __str__(self):
        return f"Payment #{self.pk} ({self.payment_status})"


class Transaction(TimeStampedModel):
    class Type(models.TextChoices):
        PAYMENT = "payment", "Payment"
        REFUND = "refund", "Refund"
        FEE = "fee", "Fee"
        PAYOUT = "payout", "Payout"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        SUCCESS = "success", "Success"
        FAILED = "failed", "Failed"

    payment = models.ForeignKey(Payment, on_delete=models.PROTECT,
                                related_name="transactions")
    bank = models.ForeignKey(Bank, on_delete=models.PROTECT,
                             related_name="transactions")
    transaction_type = models.CharField(max_length=20, choices=Type.choices)
    transaction_status = models.CharField(max_length=20, choices=Status.choices,
                                          default=Status.PENDING)
    transaction_date = models.DateTimeField(default=timezone.now)
    transaction_ref = models.CharField(max_length=150, unique=True)

    def __str__(self):
        return self.transaction_ref


class Refund(TimeStampedModel):
    class Status(models.TextChoices):
        REQUESTED = "requested", "Requested"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        COMPLETED = "completed", "Completed"

    payment = models.ForeignKey(Payment, on_delete=models.PROTECT,
                                related_name="refunds")
    refund_amount = models.DecimalField(max_digits=14, decimal_places=2,
                                        validators=[MinValueValidator(Decimal("0.01"))])
    refund_text = models.TextField(blank=True)
    refund_status = models.CharField(max_length=20, choices=Status.choices,
                                     default=Status.REQUESTED)

    def __str__(self):
        return f"Refund #{self.pk}"


class Fee(TimeStampedModel):
    fee_type = models.CharField(max_length=80, unique=True)
    fee_rate = models.DecimalField(max_digits=7, decimal_places=4,
                                   validators=[MinValueValidator(Decimal("0.0000")),
                                               MaxValueValidator(Decimal("100.0000"))])
    effective_date = models.DateTimeField(default=timezone.now)
    is_active = models.BooleanField(default=True)

    def calculate(self, amount):
        return (Decimal(amount) * self.fee_rate / Decimal("100")).quantize(
            Decimal("0.01")
        )

    def __str__(self):
        return f"{self.fee_type}: {self.fee_rate}%"


class Payout(TimeStampedModel):
    class Status(models.TextChoices):
        SCHEDULED = "scheduled", "Scheduled"
        PROCESSING = "processing", "Processing"
        PAID = "paid", "Paid"
        FAILED = "failed", "Failed"

    merchant = models.ForeignKey(Merchant, on_delete=models.PROTECT,
                                 related_name="payouts")
    merchant_account = models.ForeignKey(MerchantBankAccount, on_delete=models.PROTECT,
                                         related_name="payouts")
    period_start = models.DateTimeField()
    period_end = models.DateTimeField()
    gross_amount = models.DecimalField(max_digits=14, decimal_places=2)
    deduction = models.DecimalField(max_digits=14, decimal_places=2,
                                    default=Decimal("0.00"))
    net_amount = models.DecimalField(max_digits=14, decimal_places=2)
    payout_status = models.CharField(max_length=20, choices=Status.choices,
                                     default=Status.SCHEDULED)
    bank_ref = models.CharField(max_length=150, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Payout #{self.pk} - {self.merchant}"


class Settlement(TimeStampedModel):
    class Status(models.TextChoices):
        SCHEDULED = "scheduled", "Scheduled"
        PROCESSING = "processing", "Processing"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"

    merchant_account = models.ForeignKey(MerchantBankAccount, on_delete=models.PROTECT,
                                         related_name="settlements")
    admin = models.ForeignKey(GatewayAdmin, on_delete=models.PROTECT,
                              related_name="settlements")
    total_order_count = models.PositiveIntegerField(default=0)
    total_amount = models.DecimalField(max_digits=14, decimal_places=2,
                                       default=Decimal("0.00"))
    total_fee_amount = models.DecimalField(max_digits=14, decimal_places=2,
                                           default=Decimal("0.00"))
    payout_amount = models.DecimalField(max_digits=14, decimal_places=2,
                                        default=Decimal("0.00"))
    scheduled_date = models.DateTimeField()
    settlement_date = models.DateTimeField(null=True, blank=True)
    settlement_status = models.CharField(max_length=20, choices=Status.choices,
                                          default=Status.SCHEDULED)
    transferred_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Settlement #{self.pk}"

# Create your models here.
