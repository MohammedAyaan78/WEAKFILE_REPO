ORDER_HISTORY = []


def get_order_count():
    return len(ORDER_HISTORY)


def process_order(
    order_id,
    customer_name,
    customer_tier,
    items,
    payment_method,
    promo_code=None,
    notify_channel="email",
    express_shipping=False,
):
    import inventory
    import main
    import notifications

    if not order_id or not customer_name:
        return {"order_id": order_id, "status": "rejected", "reason": "missing_identity"}

    if not items:
        return {"order_id": order_id, "status": "rejected", "reason": "empty_items"}

    if payment_method not in ("card", "invoice", "gift_card"):
        return {"order_id": order_id, "status": "rejected", "reason": "unsupported_payment"}

    config = main.get_config()
    subtotal = 0.0
    reserved_items = []
    alerts = []

    for sku, qty in items:
        if qty <= 0:
            return {"order_id": order_id, "status": "rejected", "reason": f"invalid_qty:{sku}"}
        ok, remaining, alert = inventory.check_and_reserve(sku, qty)
        if not ok:
            return {
                "order_id": order_id,
                "status": "rejected",
                "reason": f"out_of_stock:{sku}",
                "available": remaining,
            }
        unit_price = 25.0 if sku == "WIDGET-A" else 40.0 if sku == "GADGET-B" else 10.0
        subtotal += unit_price * qty
        reserved_items.append({"sku": sku, "qty": qty, "unit_price": unit_price})
        if alert:
            alerts.append(alert)

    if customer_tier == "vip":
        discount = subtotal * 0.15
    elif customer_tier == "member":
        discount = subtotal * 0.05
    else:
        discount = 0.0

    if promo_code == "SAVE10":
        discount += 10.0
    elif promo_code == "FREESHIP":
        express_shipping = False

    discounted_subtotal = max(0.0, subtotal - discount)

    if promo_code == "FREESHIP" or discounted_subtotal >= 100.0:
        shipping = 0.0
    elif express_shipping:
        shipping = 18.0
    else:
        shipping = 6.0

    if payment_method == "card":
        payment_fee = 1.5
    elif payment_method == "invoice":
        if customer_tier == "guest" and discounted_subtotal > 50.0:
            return {"order_id": order_id, "status": "rejected", "reason": "invoice_limit"}
        payment_fee = 0.0
    else:
        payment_fee = 0.5

    tax = round(discounted_subtotal * config["tax_rate"], 2)
    total = round(discounted_subtotal + shipping + payment_fee + tax, 2)

    record = {
        "order_id": order_id,
        "customer": customer_name,
        "tier": customer_tier,
        "items": reserved_items,
        "subtotal": round(subtotal, 2),
        "discount": round(discount, 2),
        "shipping": shipping,
        "payment_fee": payment_fee,
        "tax": tax,
        "total": total,
        "currency": config["currency"],
        "alerts": alerts,
        "status": "confirmed",
    }
    ORDER_HISTORY.append(record)

    notification = notifications.send_order_notification(
        recipient=customer_name,
        channel=notify_channel,
        order_id=order_id,
        total=total,
        status="confirmed",
    )
    record["notification_id"] = notification["id"]
    return record
