from django.contrib import admin

# Register your models here.

from django.contrib import admin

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


@admin.register(Gateway)
class GatewayAdminPanel(admin.ModelAdmin):
    list_display = ("id", "name", "status", "created_at")
    search_fields = ("name",)
    list_filter = ("status",)


@admin.register(GatewayAdmin)
class GatewayAdminAccountPanel(admin.ModelAdmin):
    list_display = ("id", "name", "email", "gateway", "role", "status")
    search_fields = ("name", "email")
    list_filter = ("role", "status")
    exclude = ("password_hash",)


@admin.register(Merchant)
class MerchantAdminPanel(admin.ModelAdmin):
    list_display = (
        "id", "shop_name", "owner_name",
        "email", "phone", "status"
    )
    search_fields = ("shop_name", "email", "business_name")
    list_filter = ("status",)


@admin.register(Customer)
class CustomerAdminPanel(admin.ModelAdmin):
    list_display = ("id", "name", "username", "email", "merchant")
    search_fields = ("name", "username", "email")


@admin.register(Bank)
class BankAdminPanel(admin.ModelAdmin):
    list_display = ("id", "bank_name", "created_at")
    search_fields = ("bank_name",)


@admin.register(MerchantBankAccount)
class MerchantBankAccountAdmin(admin.ModelAdmin):
    list_display = ("id", "merchant", "bank", "currency", "status")
    exclude = ("account_number",)


@admin.register(GatewayBankAccount)
class GatewayBankAccountAdmin(admin.ModelAdmin):
    list_display = ("id", "gateway", "bank", "currency")
    exclude = ("account_number",)


@admin.register(PaymentMethod)
class PaymentMethodAdmin(admin.ModelAdmin):
    list_display = ("id", "method_name", "status", "created_at")
    list_filter = ("status",)


@admin.register(CustomerOrder)
class CustomerOrderAdmin(admin.ModelAdmin):
    list_display = (
        "id", "customer", "merchant",
        "total_amount", "currency", "order_status"
    )
    list_filter = ("order_status", "currency")


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ("id", "order", "item_name", "quantity", "sub_total")


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        "id", "order", "method", "amount",
        "currency", "payment_status", "created_at"
    )
    list_filter = ("payment_status", "currency")
    search_fields = ("provider_reference",)


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = (
        "id", "payment", "bank", "transaction_type",
        "transaction_status", "transaction_date"
    )
    list_filter = ("transaction_status", "transaction_type")


@admin.register(Refund)
class RefundAdmin(admin.ModelAdmin):
    list_display = (
        "id", "payment", "refund_amount",
        "refund_status", "created_at"
    )
    list_filter = ("refund_status",)


@admin.register(Fee)
class FeeAdmin(admin.ModelAdmin):
    list_display = (
        "id", "fee_type", "fee_rate",
        "effective_date", "is_active"
    )
    list_filter = ("fee_type", "is_active")


@admin.register(Payout)
class PayoutAdmin(admin.ModelAdmin):
    list_display = (
        "id", "merchant", "gross_amount",
        "deduction", "net_amount", "payout_status"
    )
    list_filter = ("payout_status",)


@admin.register(Settlement)
class SettlementAdmin(admin.ModelAdmin):
    list_display = (
        "id", "merchant_account", "total_amount",
        "payout_amount", "settlement_status"
    )
    list_filter = ("settlement_status",)
