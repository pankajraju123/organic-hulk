"""Import every model so Base.metadata is complete (used by Alembic)."""

from app.db.base import Base
from app.models.address import Address
from app.models.auth import OtpChallenge, RefreshToken
from app.models.cart import Cart, CartItem
from app.models.catalog import Category, Product, ProductImage, ProductVariant
from app.models.idempotency import IdempotencyKey
from app.models.inventory import Inventory
from app.models.order import Order, OrderItem
from app.models.payment import Payment
from app.models.user import User
from app.models.webhook import WebhookEvent

__all__ = [
    "Address",
    "Base",
    "Cart",
    "Category",
    "CartItem",
    "IdempotencyKey",
    "Inventory",
    "Order",
    "OrderItem",
    "OtpChallenge",
    "Payment",
    "Product",
    "ProductImage",
    "ProductVariant",
    "RefreshToken",
    "User",
    "WebhookEvent",
]
