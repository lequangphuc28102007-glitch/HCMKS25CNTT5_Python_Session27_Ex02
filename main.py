# main.py

from models import (
    BaseProduct,
    ColdStorageProduct,
    HazardousProduct,
    HybridPremiumProduct
)

from database import ProductDatabase

from utils import (
    normalize_product_name,
    format_currency,
    FedExCarrier,
    DHLCarrier,
    dispatch_to_carrier
)


# ==========================
# SAMPLE DATA
# ==========================

def load_sample_data(db):
    sample_products = [
        ColdStorageProduct(
            "AMZ0012345",
            "SALMON FILLET",
            -20,
            100
        ),

        ColdStorageProduct(
            "AMZ0012346",
            "BEEF STEAK",
            -18,
            350
        ),

        HazardousProduct(
            "AMZ0012347",
            "INDUSTRIAL ALCOHOL",
            500,
            150
        ),

        HazardousProduct(
            "AMZ0012348",
            "CHEMICAL SOLVENT",
            200,
            80
        ),

        HybridPremiumProduct(
            "AMZ0012349",
            "SPECIAL VACCINE LOT A",
            -70,
            200,
            100
        )
    ]

    for product in sample_products:
        db.add_product(product)

    db.current_product = sample_products[-1]

def show_product_type_menu():
    print("\n--- PRODUCT TYPE ---")
    print("1. Cold Storage Product")
    print("2. Hazardous Product")
    print("3. Hybrid Premium Product")

    return input("Choose (1-3): ").strip()


def show_transaction_menu():
    print("\n--- STOCK TRANSACTION ---")
    print("1. Import Stock")
    print("2. Export Stock")

    return input("Choose (1-2): ").strip()


def show_carrier_menu():
    print("\n--- SHIPPING PARTNER ---")
    print("1. FedEx")
    print("2. DHL")

    return input("Choose (1-2): ").strip()




def register_product(db):

    choice = show_product_type_menu()

    code = input(
        "Product Code (10 chars): "
    ).strip()

    if not BaseProduct.validate_product_code(code):
        print("Invalid product code!")
        return

    name = normalize_product_name(
        input("Product Name: ")
    )

    try:

        match choice:

            case "1":

                temp = float(
                    input(
                        "Required Temperature: "
                    )
                )

                product = ColdStorageProduct(
                    code,
                    name,
                    temp
                )

            case "2":

                limit = int(
                    input(
                        "Safety Limit: "
                    )
                )

                product = HazardousProduct(
                    code,
                    name,
                    limit
                )

            case "3":

                temp = float(
                    input(
                        "Required Temperature: "
                    )
                )

                limit = int(
                    input(
                        "Safety Limit: "
                    )
                )

                product = HybridPremiumProduct(
                    code,
                    name,
                    temp,
                    limit
                )

            case _:
                print("Invalid choice.")
                return

        db.add_product(product)
        db.current_product = product

        print("\nProduct registered successfully!")

    except ValueError:
        print("Invalid input!")



def view_product(db):

    product = db.current_product

    if product is None:
        print("No active product.")
        return

    print("\n--- PRODUCT INFORMATION ---")

    print(f"Type: {type(product).__name__}")
    print(f"Warehouse: {product.warehouse_name}")
    print(f"Code: {product.product_code}")
    print(f"Name: {product.product_name}")
    print(f"Stock: {product.stock_quantity}")

    if isinstance(product, ColdStorageProduct):
        print(
            f"Required Temperature: "
            f"{product.required_temperature}°C"
        )

    if isinstance(product, HazardousProduct):
        print(
            f"Safety Limit: "
            f"{product.max_safety_limit}"
        )

    print("\nMRO:")

    print(
        " -> ".join(
            cls.__name__
            for cls in product.__class__.__mro__
        )
    )


def stock_transaction(db):

    product = db.current_product

    if product is None:
        print("No active product.")
        return

    choice = show_transaction_menu()

    try:

        quantity = float(
            input("Quantity: ")
        )

        if quantity <= 0:
            raise ValueError

        match choice:

            case "1":

                product.import_stock(quantity)

                print(
                    "Import successful!"
                )

            case "2":

                result = product.export_stock(
                    quantity
                )

                print(
                    "Export successful!"
                )

                if result:

                    print(
                        f"Requested: "
                        f"{result['requested']}"
                    )

                    print(
                        f"Loss: "
                        f"{result['loss']}"
                    )

                    print(
                        f"Total Deducted: "
                        f"{result['total']}"
                    )

            case _:

                print("Invalid choice.")

    except ValueError as error:
        print(f"Error: {error}")




def cooling_cost_menu(db):

    product = db.current_product

    if product is None:
        print("No active product.")
        return

    if isinstance(
        product,
        ColdStorageProduct
    ):

        cost = (
            product.apply_cooling_cost()
        )

        print("\n--- COOLING COST ---")

        print(
            f"Current Stock: "
            f"{product.stock_quantity}"
        )

        print(
            f"Temperature: "
            f"{product.required_temperature}°C"
        )

        print(
            f"Cooling Cost: "
            f"{format_currency(cost)}"
        )

    else:

        print(
            "This feature is not supported."
        )




def operator_menu(db):

    product_a = db.current_product

    if product_a is None:
        print("No active product.")
        return

    products = db.get_all_products()

    if len(products) < 2:
        print("Need at least 2 products.")
        return

    print("\n--- PRODUCT LIST ---")

    for index, product in enumerate(products):

        print(
            f"{index + 1}. "
            f"{product.product_code}"
            f" - "
            f"{product.product_name}"
            f" ({product.stock_quantity})"
        )

    try:

        selected = int(
            input(
                "Choose Product B: "
            )
        ) - 1

        product_b = products[selected]

        print("\n--- RESULT ---")

        print(
            f"A Stock: "
            f"{product_a.stock_quantity}"
        )

        print(
            f"B Stock: "
            f"{product_b.stock_quantity}"
        )

        if product_a < product_b:

            print(
                "A has less stock than B."
            )

        else:

            print(
                "A has greater/equal stock than B."
            )

        print(
            f"Combined Stock: "
            f"{product_a + product_b}"
        )

    except (
        IndexError,
        ValueError
    ):
        print("Invalid selection.")



def carrier_menu(db):

    product = db.current_product

    if product is None:
        print("No active product.")
        return

    choice = show_carrier_menu()

    try:

        quantity = float(
            input("Quantity: ")
        )

        match choice:

            case "1":
                carrier = FedExCarrier()

            case "2":
                carrier = DHLCarrier()

            case _:
                print("Invalid choice.")
                return

        dispatch_to_carrier(
            carrier,
            product,
            quantity
        )

        print(
            f"Current Stock: "
            f"{product.stock_quantity}"
        )

    except ValueError:
        print("Invalid quantity.")




def main():

    db = ProductDatabase()

    load_sample_data(db)

    while True:
        print("\n===== AMAZON INVENTORY SIMULATOR PRO =====")
        print("1. Register New Product")
        print("2. View Product & MRO")
        print("3. Import / Export Stock")
        print("4. Cooling Cost")
        print("5. Operator Overloading")
        print("6. Dispatch To Carrier")
        print("7. Exit")
        print("==========================================")

        choice = input("Choose (1-7): ").strip()
        match choice:
                case "1":
                    register_product(db)

                case "2":
                    view_product(db)

                case "3":
                    stock_transaction(db)

                case "4":
                    cooling_cost_menu(db)

                case "5":
                    operator_menu(db)

                case "6":
                    carrier_menu(db)

                case "7":

                    print(
                        "\nThank you for using "
                        "Amazon Inventory Simulator Pro!"
                    )

                    break

                case _:

                    print(
                        "Invalid choice!"
                    )


if __name__ == "__main__":
    main()