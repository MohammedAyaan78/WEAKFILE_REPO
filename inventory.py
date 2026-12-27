STOCK = {
    "WIDGET-A": 10,
    "GADGET-B": 4,
    "CABLE-C": 25,
}


def check_and_reserve(sku, qty):
    import notifications

    current = STOCK.get(sku, 0)
    if current < qty:
        return False, current, None

    remaining = current - qty
    STOCK[sku] = remaining
    alert = None
    if remaining <= 2:
        alert = notifications.format_low_stock_alert(sku, remaining)
    return True, remaining, alert


def restock_item(sku, qty):
    import main
    import orders

    if qty <= 0:
        return {"sku": sku, "restocked": False}
    STOCK[sku] = STOCK.get(sku, 0) + qty
    return {
        "app": main.APP_NAME,
        "sku": sku,
        "new_stock": STOCK[sku],
        "orders_so_far": orders.get_order_count(),
        "restocked": True,
    }


def get_stock_summary():
    import notifications

    return {
        "stock": dict(STOCK),
        "notifications_sent": len(notifications.SENT_LOG),
    }
