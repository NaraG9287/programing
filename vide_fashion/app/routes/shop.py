"""상품 목록과 데모 장바구니 페이지."""

from flask import Blueprint, abort, redirect, render_template, request, session, url_for

shop = Blueprint("shop", __name__)

# 연동 전 화면을 확인하기 위한 예시 상품입니다.
PRODUCTS = {
    "tee": {"name": "데일리 코튼 티셔츠", "category": "상의", "price": 29000, "image": "vibe-tee"},
    "shirt": {"name": "오버핏 옥스포드 셔츠", "category": "상의", "price": 49000, "image": "vibe-shirt"},
    "knit": {"name": "소프트 라운드 니트", "category": "상의", "price": 59000, "image": "vibe-knit"},
    "pants": {"name": "스트레이트 데님 팬츠", "category": "하의", "price": 69000, "image": "vibe-pants"},
}


@shop.app_context_processor
def cart_count():
    return {"cart_count": sum(session.get("cart", {}).values())}


@shop.route("/")
def index():
    return render_template("index.html", products=PRODUCTS)


@shop.route("/cart")
def cart():
    cart_items = session.get("cart", {})
    items = [
        {"id": product_id, "product": PRODUCTS[product_id], "quantity": quantity}
        for product_id, quantity in cart_items.items()
        if product_id in PRODUCTS
    ]
    total = sum(item["product"]["price"] * item["quantity"] for item in items)
    return render_template("cart.html", items=items, total=total)


@shop.post("/cart/add")
def add_to_cart():
    product_id = request.form.get("product_id")
    if product_id not in PRODUCTS:
        abort(400, description="상품을 찾을 수 없습니다.")
    cart_items = session.get("cart", {})
    cart_items[product_id] = cart_items.get(product_id, 0) + 1
    session["cart"] = cart_items
    return redirect(url_for("shop.index"), code=303)


@shop.post("/cart/remove")
def remove_from_cart():
    cart_items = session.get("cart", {})
    cart_items.pop(request.form.get("product_id"), None)
    session["cart"] = cart_items
    return redirect(url_for("shop.cart"), code=303)


@shop.post("/checkout")
def checkout():
    cart_items = session.get("cart", {})
    if not cart_items:
        abort(400, description="주문할 상품이 없습니다.")
    total = sum(PRODUCTS[key]["price"] * quantity for key, quantity in cart_items.items() if key in PRODUCTS)
    session.pop("cart", None)
    return render_template("checkout.html", total=total)
