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
