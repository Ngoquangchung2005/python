from app.core.constants import STOCK_EXPORT, STOCK_IMPORT
from app.core.database import Database
from app.models.stock_log import StockLog
from app.repositories.product_repository import ProductRepository
from app.repositories.stock_repository import StockRepository
from app.services.exceptions import NotFoundError, StockError
from app.services.helpers import require_positive_int


class StockService:
    def __init__(
        self,
        product_repository: ProductRepository | None = None,
        stock_repository: StockRepository | None = None,
    ):
        self.product_repository = product_repository or ProductRepository()
        self.stock_repository = stock_repository or StockRepository()

    def import_stock(self, product_id: int, quantity: int, note: str = "") -> bool:
        quantity = require_positive_int(quantity, "quantity")

        with Database.transaction() as conn:
            product_repository = ProductRepository(conn)
            stock_repository = StockRepository(conn)

            product = product_repository.get_by_id(product_id)
            if product is None:
                raise NotFoundError("Không tìm thấy sản phẩm")

            product_repository.update_quantity(product_id, product.quantity + quantity)
            stock_repository.create_stock_log(product_id, STOCK_IMPORT, quantity, note)

        return True

    def export_stock(self, product_id: int, quantity: int, note: str = "") -> bool:
        quantity = require_positive_int(quantity, "quantity")

        with Database.transaction() as conn:
            product_repository = ProductRepository(conn)
            stock_repository = StockRepository(conn)

            product = product_repository.get_by_id(product_id)
            if product is None:
                raise NotFoundError("Không tìm thấy sản phẩm")
            if product.quantity < quantity:
                raise StockError("Không đủ hàng tồn kho")

            product_repository.update_quantity(product_id, product.quantity - quantity)
            stock_repository.create_stock_log(product_id, STOCK_EXPORT, quantity, note)

        return True

    def get_stock_logs(self) -> list[StockLog]:
        return self.stock_repository.get_stock_logs()

    def get_logs_by_product(self, product_id: int) -> list[StockLog]:
        return self.stock_repository.get_logs_by_product(product_id)

    def get_low_stock_products(self):
        return self.product_repository.get_low_stock_products()
