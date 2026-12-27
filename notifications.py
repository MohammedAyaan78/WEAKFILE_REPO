SENT_LOG = []


def format_low_stock_alert(sku, remaining):
    import main

    return f"[{main.APP_NAME}] Low stock for {sku}: {remaining} left"


def send_order_notification(recipient, channel, order_id, total, status):
    import inventory
    import main
    import orders

    config = main.get_config()
    if channel == "email":
        prefix = "EMAIL"
    elif channel == "sms":
        prefix = "SMS"
    elif channel == "push":
        prefix = "PUSH"
    else:
        prefix = "FALLBACK"

    entry = {
        "id": len(SENT_LOG) + 1,
        "channel": prefix,
        "recipient": recipient,
        "message": (
            f"{prefix}: Order {order_id} is {status} "
            f"({total} {config['currency']}). "
            f"Total orders: {orders.get_order_count()}"
        ),
        "widget_a_remaining": inventory.STOCK.get("WIDGET-A", 0),
    }
    SENT_LOG.append(entry)
    return entry


def get_sent_log():
    return list(SENT_LOG)
