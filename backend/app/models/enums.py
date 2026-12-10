"""Allowed values for status/role columns. Changing these requires a migration + SOT update."""

from enum import StrEnum


class OtpChannel(StrEnum):
    EMAIL = "email"  # live
    SMS = "sms"  # reserved for MSG91 (DLT); no endpoint yet


class UserRole(StrEnum):
    CUSTOMER = "customer"
    ADMIN = "admin"


class ProductStatus(StrEnum):
    DRAFT = "draft"
    ACTIVE = "active"
    ARCHIVED = "archived"


class ProductBadge(StrEnum):
    """Merchandising badges shown on product cards (at most a few per product)."""

    ORGANIC = "organic"
    BEST_SELLER = "best_seller"
    BULK_SAVE = "bulk_save"
    NEW_ARRIVAL = "new_arrival"


class CartStatus(StrEnum):
    ACTIVE = "active"
    CONVERTED = "converted"
    ABANDONED = "abandoned"


class OrderStatus(StrEnum):
    PENDING_PAYMENT = "pending_payment"  # online: awaiting Razorpay
    CONFIRMED = "confirmed"  # COD: accepted at placement, cash collected on delivery
    PAID = "paid"
    FULFILLED = "fulfilled"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"
    PARTIALLY_REFUNDED = "partially_refunded"


class PaymentMethod(StrEnum):
    ONLINE = "online"  # Razorpay: UPI, cards, netbanking, wallets
    COD = "cod"


class PaymentProvider(StrEnum):
    RAZORPAY = "razorpay"
    COD = "cod"  # cash collected by the courier; no external gateway
    SIMULATED = "simulated"  # local/test fake gateway speaking Razorpay's webhook format


class CancellationReason(StrEnum):
    CUSTOMER = "customer"  # POST /orders/{id}/cancel
    PAYMENT_FAILED = "payment_failed"  # gateway reported a failed or cancelled payment
    PAYMENT_EXPIRED = "payment_expired"  # unpaid past the stock hold window
    SELLER = "seller"  # admin cancelled (out of stock, cannot deliver, …)
    DELIVERY_FAILED = "delivery_failed"  # COD returned undelivered / refused at the door


class PaymentStatus(StrEnum):
    REQUIRES_ACTION = "requires_action"
    PROCESSING = "processing"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    REFUNDED = "refunded"
    PARTIALLY_REFUNDED = "partially_refunded"


class WebhookEventStatus(StrEnum):
    RECEIVED = "received"
    PROCESSED = "processed"
    FAILED = "failed"
    IGNORED = "ignored"


class IdempotencyStatus(StrEnum):
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
