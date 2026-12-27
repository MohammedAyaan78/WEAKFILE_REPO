import inventory
import notifications
import orders

APP_NAME = "weak_archlens_test"
DEFAULT_CURRENCY = "USD"


def get_config():
    return {
        "app": APP_NAME,
        "currency": DEFAULT_CURRENCY,
        "tax_rate": 0.08,
    }


def run_demo():
    first = orders.process_order(
        order_id="ORD-1001",
        customer_name="Alice",
        customer_tier="vip",
        items=[("WIDGET-A", 2), ("GADGET-B", 3)],
        payment_method="card",
        promo_code="SAVE10",
        notify_channel="email",
        express_shipping=True,
    )
    second = orders.process_order(
        order_id="ORD-1002",
        customer_name="Bob",
        customer_tier="guest",
        items=[("CABLE-C", 1)],
        payment_method="invoice",
        promo_code=None,
        notify_channel="sms",
        express_shipping=False,
    )
    return {
        "app": APP_NAME,
        "orders": [first, second],
        "inventory_summary": inventory.get_stock_summary(),
        "notifications": notifications.get_sent_log(),
    }


if __name__ == "__main__":
    print(run_demo())
