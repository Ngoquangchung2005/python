from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Any

logger = logging.getLogger(__name__)

from app.core.constants import (
    CUSTOMER_STATUS_ACTIVE,
    INVOICE_CODE_FORMAT,
    INVOICE_STATUS_PAID,
    INVOICE_STATUS_PENDING,
    PAYMENT_BANK_TRANSFER,
    PAYMENT_CARD,
    PAYMENT_CASH,
    PRODUCT_STATUS_ACTIVE,
    STOCK_EXPORT,
)
from app.core.database import Database
from app.models.product import Product
from app.repositories.customer_repository import CustomerRepository
from app.repositories.invoice_repository import InvoiceRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.stock_repository import StockRepository
from app.repositories.user_repository import UserRepository
from app.services.exceptions import NotFoundError, StockError, ValidationError
from app.services.helpers import require_positive_int, to_decimal
from app.services.loyalty_service import LoyaltyService
from app.services.sepay_webhook_server import find_matching_sepay_transaction


@dataclass
class CartItem:
    product_id: int
    product_code: str
    name: str
    price: Decimal
    quantity: int

    @property
    def subtotal(self) -> Decimal:
        return self.price * self.quantity

    def to_dict(self) -> dict[str, Any]:
        return {
            "product_id": self.product_id,
            "product_code": self.product_code,
            "name": self.name,
            "price": self.price,
            "quantity": self.quantity,
            "subtotal": self.subtotal,
        }


class SaleService:
    VALID_PAYMENT_METHODS = {PAYMENT_CASH, PAYMENT_BANK_TRANSFER, PAYMENT_CARD}

    def __init__(
        self,
        product_repository: ProductRepository | None = None,
        invoice_repository: InvoiceRepository | None = None,
        stock_repository: StockRepository | None = None,
        customer_repository: CustomerRepository | None = None,
        user_repository: UserRepository | None = None,
    ):
        self.product_repository = product_repository or ProductRepository()
        self.invoice_repository = invoice_repository or InvoiceRepository()
        self.stock_repository = stock_repository or StockRepository()
        self.customer_repository = customer_repository or CustomerRepository()
        self.user_repository = user_repository or UserRepository()

    def generate_invoice_code(self) -> str:
        return datetime.now().strftime(INVOICE_CODE_FORMAT)

    def add_product_to_cart(
        self,
        cart_items: list[dict[str, Any]] | None,
        product_code: str,
        quantity: int = 1,
    ) -> list[dict[str, Any]]:
        quantity = require_positive_int(quantity, "quantity")
        product_code = (product_code or "").strip()
        if not product_code:
            raise ValidationError("Mã sản phẩm là bắt buộc")

        product = self.product_repository.find_by_code(product_code)
        self._ensure_sellable_product(product)

        cart = self._normalize_cart(cart_items or [])
        existing = next(
            (item for item in cart if item.product_code == product.product_code),
            None,
        )
        new_quantity = quantity if existing is None else existing.quantity + quantity
        if new_quantity > product.quantity:
            raise StockError("Không đủ hàng tồn kho")

        if existing is None:
            cart.append(self._cart_item_from_product(product, quantity))
        else:
            existing.quantity = new_quantity

        return [item.to_dict() for item in cart]

    def update_cart_quantity(
        self,
        cart_items: list[dict[str, Any]],
        product_code: str,
        quantity: int,
    ) -> list[dict[str, Any]]:
        quantity = require_positive_int(quantity, "quantity")
        cart = self._normalize_cart(cart_items)

        item = next((entry for entry in cart if entry.product_code == product_code), None)
        if item is None:
            raise NotFoundError("Không tìm thấy sản phẩm trong giỏ hàng")

        product = self.product_repository.find_by_code(product_code)
        self._ensure_sellable_product(product)
        if quantity > product.quantity:
            raise StockError("Không đủ hàng tồn kho")

        item.quantity = quantity
        return [entry.to_dict() for entry in cart]

    def remove_from_cart(
        self,
        cart_items: list[dict[str, Any]],
        product_code: str,
    ) -> list[dict[str, Any]]:
        cart = [
            item
            for item in self._normalize_cart(cart_items)
            if item.product_code != product_code
        ]
        return [item.to_dict() for item in cart]

    def calculate_total(self, cart_items: list[dict[str, Any]]) -> Decimal:
        cart = self._normalize_cart(cart_items)
        return sum((item.subtotal for item in cart), Decimal("0"))

    def calculate_checkout_summary(
        self,
        cart_items: list[dict[str, Any]],
        customer_id: int | None = None,
    ) -> dict[str, Decimal | str]:
        subtotal = self.calculate_total(cart_items)
        discount_amount = Decimal("0")
        discount_percent = Decimal("0")
        rank_level = ""

        if customer_id is not None:
            customer = self.customer_repository.get_customer_by_id(customer_id)
            if customer is None or customer.status != CUSTOMER_STATUS_ACTIVE:
                raise NotFoundError("Không tìm thấy hội viên đang hoạt động")
            rank_level = customer.rank_level
            loyalty_service = LoyaltyService(self.customer_repository)
            discount_amount, discount_percent = loyalty_service.calculate_discount(
                subtotal,
                rank_level,
            )

        return {
            "subtotal": subtotal,
            "discount_amount": min(discount_amount, subtotal),
            "discount_percent": discount_percent,
            "total_amount": max(Decimal("0"), subtotal - discount_amount),
            "rank_level": rank_level,
        }

    def checkout(
        self,
        cart_items: list[dict[str, Any]],
        user_id: int,
        customer_id: int | None,
        customer_money,
        payment_method: str = PAYMENT_CASH,
        export_pdf: bool = True,
        invoice_code: str | None = None,
    ) -> dict[str, Any]:
        cart = self._normalize_cart(cart_items)
        if not cart:
            raise ValidationError("Giỏ hàng đang trống")

        if payment_method not in self.VALID_PAYMENT_METHODS:
            raise ValidationError("Phương thức thanh toán không hợp lệ")

        subtotal_amount = self.calculate_total([item.to_dict() for item in cart])
        discount_amount = Decimal("0")
        discount_percent = Decimal("0")
        total_amount = subtotal_amount
        customer_money_value = self._calculate_customer_money(
            customer_money,
            total_amount,
            payment_method,
        )
        change_money = (
            customer_money_value - total_amount
            if payment_method == PAYMENT_CASH
            else Decimal("0")
        )

        invoice_code = (invoice_code or "").strip() or self.generate_invoice_code()
        earned_points = 0
        cashier_name = ""
        updated_customer = None
        verified_cart: list[CartItem] = []

        with Database.transaction() as conn:
            product_repository = ProductRepository(conn)
            invoice_repository = InvoiceRepository(conn)
            stock_repository = StockRepository(conn)
            customer_repository = CustomerRepository(conn)
            user_repository = UserRepository(conn)

            cashier = user_repository.get_user_by_id(user_id)
            if cashier is None:
                raise NotFoundError("Không tìm thấy nhân viên")
            cashier_name = cashier.full_name

            if customer_id is not None:
                customer = customer_repository.get_customer_by_id(customer_id)
                if customer is None or customer.status != CUSTOMER_STATUS_ACTIVE:
                    raise NotFoundError("Không tìm thấy hội viên đang hoạt động")
                loyalty_service = LoyaltyService(customer_repository)
                discount_amount, discount_percent = loyalty_service.calculate_discount(
                    subtotal_amount,
                    customer.rank_level,
                )
                discount_amount = min(discount_amount, subtotal_amount)
                total_amount = subtotal_amount - discount_amount
                customer_money_value = self._calculate_customer_money(
                    customer_money,
                    total_amount,
                    payment_method,
                )
                change_money = (
                    customer_money_value - total_amount
                    if payment_method == PAYMENT_CASH
                    else Decimal("0")
                )

            for item in cart:
                product = product_repository.get_by_id(item.product_id)
                self._ensure_sellable_product(product)
                if product.quantity < item.quantity:
                    raise StockError(f"Không đủ tồn kho cho sản phẩm {product.product_code}")
                verified_cart.append(
                    self._cart_item_from_product(product, item.quantity)
                )

            invoice_id = invoice_repository.create_invoice(
                {
                    "invoice_code": invoice_code,
                    "user_id": user_id,
                    "customer_id": customer_id,
                    "subtotal_amount": subtotal_amount,
                    "discount_amount": discount_amount,
                    "discount_percent": discount_percent,
                    "total_amount": total_amount,
                    "customer_money": customer_money_value,
                    "change_money": change_money,
                    "payment_method": payment_method,
                }
            )

            for item in verified_cart:
                invoice_repository.create_invoice_detail(
                    {
                        "invoice_id": invoice_id,
                        "product_id": item.product_id,
                        "quantity": item.quantity,
                        "price": item.price,
                        "subtotal": item.subtotal,
                    }
                )

                product = product_repository.get_by_id(item.product_id)
                if product.quantity < item.quantity:
                    raise StockError(f"Không đủ tồn kho cho sản phẩm {product.product_code}")
                product_repository.update_quantity(
                    item.product_id,
                    product.quantity - item.quantity,
                )
                stock_repository.create_stock_log(
                    item.product_id,
                    STOCK_EXPORT,
                    item.quantity,
                    f"Sale invoice {invoice_code}",
                )

            if customer_id is not None:
                loyalty_service = LoyaltyService(customer_repository)
                earned_points = loyalty_service.calculate_earned_points(total_amount)
                updated_customer = loyalty_service.apply_points_after_payment(
                    customer_id,
                    total_amount,
                )

        pdf_path = None
        if export_pdf:
            pdf_path = self._export_invoice_pdf(
                invoice_code=invoice_code,
                user_id=user_id,
                customer_id=customer_id,
                cashier_name=cashier_name,
                payment_method=payment_method,
                subtotal_amount=subtotal_amount,
                discount_amount=discount_amount,
                discount_percent=discount_percent,
                total_amount=total_amount,
                customer_money=customer_money_value,
                change_money=change_money,
                cart=verified_cart,
                earned_points=earned_points,
                customer=updated_customer,
            )

        return {
            "invoice_id": invoice_id,
            "invoice_code": invoice_code,
            "total_amount": total_amount,
            "subtotal_amount": subtotal_amount,
            "discount_amount": discount_amount,
            "discount_percent": discount_percent,
            "customer_money": customer_money_value,
            "change_money": change_money,
            "payment_method": payment_method,
            "customer_id": customer_id,
            "earned_points": earned_points,
            "pdf_path": pdf_path,
        }

    def create_pending_invoice(
        self,
        cart_items: list[dict[str, Any]],
        user_id: int,
        customer_id: int | None,
        payment_method: str = PAYMENT_BANK_TRANSFER,
        invoice_code: str | None = None,
        export_pdf: bool = True,
    ) -> dict[str, Any]:
        cart = self._normalize_cart(cart_items)
        if not cart:
            raise ValidationError("Giá» hÃ ng Ä‘ang trá»‘ng")
        if payment_method not in self.VALID_PAYMENT_METHODS:
            raise ValidationError("PhÆ°Æ¡ng thá»©c thanh toÃ¡n khÃ´ng há»£p lá»‡")

        subtotal_amount = self.calculate_total([item.to_dict() for item in cart])
        discount_amount = Decimal("0")
        discount_percent = Decimal("0")
        total_amount = subtotal_amount
        invoice_code = (invoice_code or "").strip() or self.generate_invoice_code()
        cashier_name = ""
        customer = None
        verified_cart: list[CartItem] = []

        with Database.transaction() as conn:
            product_repository = ProductRepository(conn)
            invoice_repository = InvoiceRepository(conn)
            customer_repository = CustomerRepository(conn)
            user_repository = UserRepository(conn)

            cashier = user_repository.get_user_by_id(user_id)
            if cashier is None:
                raise NotFoundError("KhÃ´ng tÃ¬m tháº¥y nhÃ¢n viÃªn")
            cashier_name = cashier.full_name

            if customer_id is not None:
                customer = customer_repository.get_customer_by_id(customer_id)
                if customer is None or customer.status != CUSTOMER_STATUS_ACTIVE:
                    raise NotFoundError("KhÃ´ng tÃ¬m tháº¥y há»™i viÃªn Ä‘ang hoáº¡t Ä‘á»™ng")
                loyalty_service = LoyaltyService(customer_repository)
                discount_amount, discount_percent = loyalty_service.calculate_discount(
                    subtotal_amount,
                    customer.rank_level,
                )
                discount_amount = min(discount_amount, subtotal_amount)
                total_amount = subtotal_amount - discount_amount

            for item in cart:
                product = product_repository.get_by_id(item.product_id)
                self._ensure_sellable_product(product)
                if product.quantity < item.quantity:
                    raise StockError(f"KhÃ´ng Ä‘á»§ tá»“n kho cho sáº£n pháº©m {product.product_code}")
                verified_cart.append(self._cart_item_from_product(product, item.quantity))

            invoice_id = invoice_repository.create_invoice(
                {
                    "invoice_code": invoice_code,
                    "user_id": user_id,
                    "customer_id": customer_id,
                    "subtotal_amount": subtotal_amount,
                    "discount_amount": discount_amount,
                    "discount_percent": discount_percent,
                    "total_amount": total_amount,
                    "customer_money": total_amount,
                    "change_money": Decimal("0"),
                    "payment_method": payment_method,
                    "status": INVOICE_STATUS_PENDING,
                }
            )
            for item in verified_cart:
                invoice_repository.create_invoice_detail(
                    {
                        "invoice_id": invoice_id,
                        "product_id": item.product_id,
                        "quantity": item.quantity,
                        "price": item.price,
                        "subtotal": item.subtotal,
                    }
                )

        pdf_path = None
        if export_pdf:
            pdf_path = self._export_invoice_pdf(
                invoice_code=invoice_code,
                cashier_name=cashier_name,
                payment_method=payment_method,
                subtotal_amount=subtotal_amount,
                discount_amount=discount_amount,
                discount_percent=discount_percent,
                total_amount=total_amount,
                customer_money=total_amount,
                change_money=Decimal("0"),
                cart=verified_cart,
                customer=customer,
                invoice_status=INVOICE_STATUS_PENDING,
                payment_reference=invoice_code,
                include_payment_qr=payment_method == PAYMENT_BANK_TRANSFER,
            )

        return {
            "invoice_id": invoice_id,
            "invoice_code": invoice_code,
            "total_amount": total_amount,
            "payment_method": payment_method,
            "status": INVOICE_STATUS_PENDING,
            "pdf_path": pdf_path,
        }

    def list_pending_invoices(self, limit: int = 30) -> list[dict[str, Any]]:
        return self.invoice_repository.get_pending_invoices(limit)

    def complete_pending_invoice(self, invoice_id: int) -> dict[str, Any]:
        with Database.transaction() as conn:
            invoice_repository = InvoiceRepository(conn)
            product_repository = ProductRepository(conn)
            stock_repository = StockRepository(conn)
            customer_repository = CustomerRepository(conn)
            user_repository = UserRepository(conn)

            invoice = invoice_repository.get_invoice_by_id(invoice_id)
            if invoice is None:
                raise NotFoundError("KhÃ´ng tÃ¬m tháº¥y hÃ³a Ä‘Æ¡n")
            if invoice.status != INVOICE_STATUS_PENDING:
                raise ValidationError("HÃ³a Ä‘Æ¡n khÃ´ng á»Ÿ tráº¡ng thÃ¡i chá» thanh toÃ¡n")

            details = invoice_repository.get_invoice_details(invoice_id)
            for detail in details:
                product = product_repository.get_by_id(detail.product_id)
                self._ensure_sellable_product(product)
                if product.quantity < detail.quantity:
                    raise StockError(f"KhÃ´ng Ä‘á»§ tá»“n kho cho sáº£n pháº©m {product.product_code}")
                product_repository.update_quantity(
                    detail.product_id,
                    product.quantity - detail.quantity,
                )
                stock_repository.create_stock_log(
                    detail.product_id,
                    STOCK_EXPORT,
                    detail.quantity,
                    f"Sale invoice {invoice.invoice_code}",
                )

            updated_customer = None
            earned_points = 0
            if invoice.customer_id is not None:
                loyalty_service = LoyaltyService(customer_repository)
                earned_points = loyalty_service.calculate_earned_points(invoice.total_amount)
                updated_customer = loyalty_service.apply_points_after_payment(
                    invoice.customer_id,
                    invoice.total_amount,
                )

            invoice_repository.update_status(invoice_id, INVOICE_STATUS_PAID)
            cashier = user_repository.get_user_by_id(invoice.user_id) if invoice.user_id else None

        return {
            "invoice_id": invoice_id,
            "invoice_code": invoice.invoice_code,
            "total_amount": invoice.total_amount,
            "payment_method": invoice.payment_method,
            "status": INVOICE_STATUS_PAID,
            "earned_points": earned_points,
            "customer": updated_customer,
            "cashier_name": cashier.full_name if cashier else "",
        }

    def complete_matching_pending_invoices(self) -> list[dict[str, Any]]:
        completed = []
        for invoice in self.list_pending_invoices(100):
            if invoice.get("payment_method") != PAYMENT_BANK_TRANSFER:
                continue
            if find_matching_sepay_transaction(invoice.get("invoice_code"), invoice.get("total_amount")) is None:
                continue
            completed.append(self.complete_pending_invoice(int(invoice["id"])))
        return completed

    def reprint_pending_invoice(self, invoice_id: int) -> str | None:
        invoice = self.invoice_repository.get_invoice_by_id(invoice_id)
        if invoice is None:
            raise NotFoundError("KhÃ´ng tÃ¬m tháº¥y hÃ³a Ä‘Æ¡n")
        if invoice.status != INVOICE_STATUS_PENDING:
            raise ValidationError("Chá»‰ in láº¡i phiáº¿u táº¡m tÃ­nh cho hÃ³a Ä‘Æ¡n Ä‘ang chá»")

        details = self.invoice_repository.get_invoice_details(invoice_id)
        cart = []
        for detail in details:
            product = self.product_repository.get_by_id(detail.product_id)
            cart.append(
                CartItem(
                    product_id=detail.product_id,
                    product_code=getattr(product, "product_code", str(detail.product_id)),
                    name=getattr(product, "name", ""),
                    price=detail.price,
                    quantity=detail.quantity,
                )
            )
        customer = (
            self.customer_repository.get_customer_by_id(invoice.customer_id)
            if invoice.customer_id is not None
            else None
        )
        return self._export_invoice_pdf(
            invoice_code=invoice.invoice_code,
            payment_method=invoice.payment_method,
            subtotal_amount=invoice.subtotal_amount,
            discount_amount=invoice.discount_amount,
            discount_percent=invoice.discount_percent,
            total_amount=invoice.total_amount,
            customer_money=invoice.customer_money or invoice.total_amount,
            change_money=invoice.change_money or Decimal("0"),
            cart=cart,
            customer=customer,
            invoice_status=INVOICE_STATUS_PENDING,
            payment_reference=invoice.invoice_code,
            include_payment_qr=invoice.payment_method == PAYMENT_BANK_TRANSFER,
        )

    def _normalize_cart(self, cart_items: list[dict[str, Any]]) -> list[CartItem]:
        normalized: list[CartItem] = []
        for item in cart_items:
            if isinstance(item, CartItem):
                normalized.append(item)
                continue

            quantity = require_positive_int(item.get("quantity", 0), "quantity")
            price = to_decimal(item.get("price", 0), "price")
            normalized.append(
                CartItem(
                    product_id=int(item["product_id"]),
                    product_code=str(item["product_code"]),
                    name=str(item["name"]),
                    price=price,
                    quantity=quantity,
                )
            )
        return normalized

    def _cart_item_from_product(self, product: Product, quantity: int) -> CartItem:
        return CartItem(
            product_id=product.id,
            product_code=product.product_code,
            name=product.name,
            price=product.price,
            quantity=quantity,
        )

    def _ensure_sellable_product(self, product: Product | None) -> None:
        if product is None:
            raise NotFoundError("Sản phẩm không có trong kho")
        if product.status != PRODUCT_STATUS_ACTIVE:
            raise ValidationError("Sản phẩm đang bị ẩn hoặc ngừng bán")

    def _calculate_customer_money(
        self,
        customer_money,
        total_amount: Decimal,
        payment_method: str,
    ) -> Decimal:
        if payment_method != PAYMENT_CASH:
            return total_amount if customer_money in (None, "", 0, 0.0) else to_decimal(
                customer_money,
                "customer_money",
            )

        money = to_decimal(customer_money, "customer_money")
        if money < total_amount:
            raise ValidationError("Số tiền khách đưa không đủ")
        return money

    def _export_invoice_pdf(self, **invoice_payload) -> str | None:
        try:
            from app.utils.invoice_pdf import export_invoice_pdf
        except ModuleNotFoundError:
            logger.warning("Thiếu thư viện reportlab, không xuất được PDF hóa đơn")
            return None

        return export_invoice_pdf(**invoice_payload)
