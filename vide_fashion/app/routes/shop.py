"""상품 목록과 데모 장바구니 페이지."""

import os
from uuid import UUID

from flask import Blueprint, abort, current_app, redirect, render_template, request, session, url_for
from httpx import HTTPError, InvalidURL
from postgrest.exceptions import APIError
from supabase import create_client
from supabase._sync.client import SupabaseException

shop = Blueprint("shop", __name__)


class ProductLookupError(Exception):
    pass


def fetch_products(*, featured=False, product_ids=None):
    try:
        url = os.getenv("SUPABASE_URL")
        key = os.getenv("SUPABASE_PUBLISHABLE_KEY")
        if not url or not key:
            raise ValueError("SUPABASE_URL과 SUPABASE_PUBLISHABLE_KEY를 설정하세요.")
        query = (
            create_client(url, key)
            .table("products")
            .select("id,name,price,sale_price,thumbnail_url")
            .eq("is_active", True)
        )
        if featured:
            query = query.eq("is_featured", True).limit(4)
        if product_ids is not None:
            query = query.in_("id", product_ids)
        return query.execute().data
    except (HTTPError, InvalidURL, APIError, SupabaseException, ValueError) as exc:
        current_app.logger.exception("Supabase 상품 조회에 실패했습니다.")
        raise ProductLookupError from exc


def selling_price(product):
    return product["sale_price"] if product["sale_price"] is not None else product["price"]


def cart_contents():
    cart_items = session.get("cart", {})
    valid_ids = []
    for product_id in cart_items:
        try:
            UUID(product_id)
        except ValueError:
            continue
        valid_ids.append(product_id)
    try:
        products = fetch_products(product_ids=valid_ids) if valid_ids else []
    except ProductLookupError:
        abort(503, description="상품 정보를 불러올 수 없습니다. 잠시 후 다시 시도해 주세요.")
    products_by_id = {str(product["id"]): product for product in products}
    items = []
    for product_id, quantity in cart_items.items():
        product = products_by_id.get(product_id)
        if product is None:
            items.append({"id": product_id, "quantity": quantity, "available": False})
        else:
            items.append({
                "id": product_id,
                "quantity": quantity,
                "available": True,
                "product": {"name": product["name"], "price": selling_price(product)},
            })
    return items


@shop.app_context_processor
def cart_count():
    return {"cart_count": sum(session.get("cart", {}).values())}


@shop.route("/")
def index():
    try:
        products = fetch_products(featured=True)
    except ProductLookupError:
        products = []
    for product in products:
        product["formatted_price"] = "{:,}원".format(selling_price(product))
    return render_template("index.html", products=products)


@shop.route("/cart")
def cart():
    items = cart_contents()
    total = sum(item["product"]["price"] * item["quantity"] for item in items if item["available"])
    return render_template("cart.html", items=items, total=total,
                           has_unavailable=any(not item["available"] for item in items))


@shop.post("/cart/add")
def add_to_cart():
    product_id = request.form.get("product_id")
    try:
        product_id = str(UUID(product_id))
    except (ValueError, TypeError, AttributeError):
        abort(400, description="상품을 찾을 수 없습니다.")
    try:
        products = fetch_products(product_ids=[product_id])
    except ProductLookupError:
        abort(503, description="상품 정보를 불러올 수 없습니다. 잠시 후 다시 시도해 주세요.")
    if not products:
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
    if not session.get("cart", {}):
        abort(400, description="주문할 상품이 없습니다.")
    items = cart_contents()
    if any(not item["available"] for item in items):
        abort(400, description="판매 중지된 상품을 장바구니에서 삭제해 주세요.")
    total = sum(item["product"]["price"] * item["quantity"] for item in items)
    session.pop("cart", None)
    return render_template("checkout.html", total=total)
