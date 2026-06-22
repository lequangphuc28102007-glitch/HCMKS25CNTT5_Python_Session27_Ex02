from models import *

def format_name(name):
    return(" ".join(name.upper().split()))

def format_quantity(quantity):
    return f"{quantity:.2f}"

def validate_positive_quatity(quantity):
    if quantity <= 0:
        raise ValueError("quantity must be positive")
    
    return True

class FedExcarier:
    def ship_package(self, product, quantity):
        print(
            f"[Fedex] processing"
            f"{product.product_code}"
        )

        product.export_stock(quantity)

class DHLCarrier:
    def ship_package(self, product, quantity):
        print(
            f"[DHL] Processing "
            f"{product.product_code}"
        )

        product.export_stock(
            quantity
        )

def dispatch_to_carrier(carrier_agent, product, quantity):

    try:
        carrier_agent.ship_package(
            product,
            quantity
        )

        print(
            "Carrier accepted "
            "the shipment."
        )

    except AttributeError:
        print(
            "Invalid carrier."
        )