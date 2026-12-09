"""Import every model so Base.metadata is complete (used by Alembic)."""

from app.db.base import Base
from app.models.cart import Cart, CartItem
from app.models.catalog import Product, ProductVariant
from app.models.idempotency import IdempotencyKey
from app.models.inventory import Inventory
from app.models.order import Order, OrderItem
from app.models.payment import Payment
from app.models.user import User
from app.models.webhook import WebhookEvent

__all__ = [
    "Base",
    "Cart",
    "CartItem",
    "IdempotencyKey",
    "Inventory",
    "Order",
    "OrderItem",
    "Payment",
    "Product",
    "ProductVariant",
    "User",
    "WebhookEvent",
]
