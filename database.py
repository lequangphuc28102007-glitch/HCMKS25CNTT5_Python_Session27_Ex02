from models import *
from utils import *

class ProductDatabase:
    def __init__(self):
        self.products = []
        self.current_product = None

    def add_product(self, product):
        self.products.append(product)

    def get_all_product(self):
        return self.products
    
    def find_product(self, product_code):
        for product in self.products:
            if(product.product_code == product_code):
                return product_code
            
        return None
    
    def set_current_product(self, product_code):
        product =  self.find_product(product_code)

        if product:
            self.current_product = product
            return True
        
        return False
    
    def dispatch_to_carrier(carrier_agent, product, quantity):
        try:
            carrier_agent.ship_package(product, quantity)
            print("carrier accepted"
                "the shipment")
            
        except AttributeError:
            print("invalid carrier")
