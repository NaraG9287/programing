import unittest

from app import create_app


class ShopTest(unittest.TestCase):
    def setUp(self):
        app = create_app()
        app.config.update(TESTING=True, SECRET_KEY="test-key")
        self.client = app.test_client()

    def test_home_displays_four_products(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data.count(b"https://picsum.photos/seed/"), 4)
        self.assertIn("VIBE-FASHION", response.get_data(as_text=True))

    def test_cart_and_demo_checkout(self):
        self.client.post("/cart/add", data={"product_id": "tee"})
        self.client.post("/cart/add", data={"product_id": "tee"})
        response = self.client.get("/cart")
        self.assertIn("58,000원", response.get_data(as_text=True))
        response = self.client.post("/checkout")
        self.assertIn("실제 결제는 진행되지 않았습니다", response.get_data(as_text=True))
        self.assertIn("장바구니가 비어 있어요", self.client.get("/cart").get_data(as_text=True))

    def test_invalid_product_and_empty_checkout(self):
        self.assertEqual(self.client.post("/cart/add", data={"product_id": "missing"}).status_code, 400)
        self.assertEqual(self.client.post("/checkout").status_code, 400)

    def test_remove_item(self):
        self.client.post("/cart/add", data={"product_id": "tee"})
        response = self.client.post("/cart/remove", data={"product_id": "tee"})
        self.assertEqual(response.status_code, 303)
        self.assertIn("장바구니가 비어 있어요", self.client.get("/cart").get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
