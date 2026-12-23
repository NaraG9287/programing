import unittest
from unittest.mock import MagicMock, patch

from httpx import ConnectError

from app import create_app


PRODUCT_ID = "00000000-0000-4000-8000-000000000001"
PRODUCT = {
    "id": PRODUCT_ID,
    "name": "베이직 크롭 티셔츠",
    "price": 29900,
    "sale_price": 19900,
    "thumbnail_url": "https://example.com/tee.jpg",
}


class ShopTest(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict("os.environ", {
            "SUPABASE_URL": "https://example.supabase.co",
            "SUPABASE_PUBLISHABLE_KEY": "test-key",
        })
        self.env.start()
        self.addCleanup(self.env.stop)
        self.create_client = patch("app.routes.shop.create_client").start()
        self.addCleanup(patch.stopall)
        self.query = MagicMock()
        self.create_client.return_value.table.return_value.select.return_value = self.query
        self.query.eq.return_value = self.query
        self.query.limit.return_value = self.query
        self.query.in_.return_value = self.query
        self.query.execute.return_value.data = [PRODUCT.copy()]
        app = create_app()
        app.config.update(TESTING=True, SECRET_KEY="test-key")
        self.client = app.test_client()

    def test_home_displays_featured_products_with_sale_and_regular_prices(self):
        regular = {
            "id": "00000000-0000-4000-8000-000000000002",
            "name": "와이드 데님 팬츠",
            "price": 39900,
            "sale_price": None,
            "thumbnail_url": "https://example.com/pants.jpg",
        }
        self.query.execute.return_value.data = [PRODUCT.copy(), regular]
        response = self.client.get("/")
        html = response.get_data(as_text=True)
        self.assertEqual(response.status_code, 200)
        for expected in ("베이직 크롭 티셔츠", "19,900원", "https://example.com/tee.jpg",
                         "와이드 데님 팬츠", "39,900원", "https://example.com/pants.jpg"):
            self.assertIn(expected, html)
        self.create_client.assert_called_with("https://example.supabase.co", "test-key")
        self.query.eq.assert_any_call("is_active", True)
        self.query.eq.assert_any_call("is_featured", True)
        self.query.limit.assert_called_once_with(4)

    def test_home_connection_error_logs_and_displays_empty_list(self):
        self.query.execute.side_effect = ConnectError("connection failed")
        with self.assertLogs("app", level="ERROR") as logs:
            response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("베이직 크롭 티셔츠", response.get_data(as_text=True))
        self.assertIn("Supabase 상품 조회에 실패했습니다", "\n".join(logs.output))

    def test_home_missing_configuration_logs_and_displays_empty_list(self):
        with patch.dict("os.environ", {"SUPABASE_URL": ""}):
            with self.assertLogs("app", level="ERROR"):
                response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("베이직 크롭 티셔츠", response.get_data(as_text=True))
        self.create_client.assert_not_called()

    def test_cart_and_demo_checkout_use_current_sale_price(self):
        for _ in range(2):
            self.assertEqual(self.client.post("/cart/add", data={"product_id": PRODUCT_ID}).status_code, 303)
        response = self.client.get("/cart")
        self.assertIn("39,800원", response.get_data(as_text=True))
        response = self.client.post("/checkout")
        self.assertIn("39,800원", response.get_data(as_text=True))
        self.assertIn("실제 결제는 진행되지 않았습니다", response.get_data(as_text=True))
        self.assertIn("장바구니가 비어 있어요", self.client.get("/cart").get_data(as_text=True))
        self.query.in_.assert_any_call("id", [PRODUCT_ID])

    def test_invalid_product_and_empty_checkout(self):
        self.assertEqual(self.client.post("/cart/add", data={"product_id": "missing"}).status_code, 400)
        self.query.execute.return_value.data = []
        self.assertEqual(self.client.post("/cart/add", data={"product_id": PRODUCT_ID}).status_code, 400)
        self.assertEqual(self.client.post("/checkout").status_code, 400)

    def test_unavailable_product_can_be_removed_but_not_ordered(self):
        self.client.post("/cart/add", data={"product_id": PRODUCT_ID})
        self.query.execute.return_value.data = []
        self.assertIn("판매 중지된 상품", self.client.get("/cart").get_data(as_text=True))
        self.assertEqual(self.client.post("/checkout").status_code, 400)
        response = self.client.post("/cart/remove", data={"product_id": PRODUCT_ID})
        self.assertEqual(response.status_code, 303)
        self.assertIn("장바구니가 비어 있어요", self.client.get("/cart").get_data(as_text=True))

    def test_checkout_connection_failure_preserves_cart(self):
        self.client.post("/cart/add", data={"product_id": PRODUCT_ID})
        self.query.execute.side_effect = ConnectError("connection failed")
        with self.assertLogs("app", level="ERROR"):
            self.assertEqual(self.client.post("/checkout").status_code, 503)
        with self.client.session_transaction() as session:
            self.assertEqual(session["cart"], {PRODUCT_ID: 1})


if __name__ == "__main__":
    unittest.main()
