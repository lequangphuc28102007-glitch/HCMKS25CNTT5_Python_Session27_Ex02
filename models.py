from abc import ABC, abstractmethod

class BaseProduct:

    warehouse_name = "Amazon Logistics"
    base_storage_fee = 5000 

    def __init__(self, product_code, product_name, stock_quantity: float = 0):
        
        self.product_code = product_code
        self.product_name = product_name
        self.__stock_quantity = stock_quantity
    @property
    def stock_quantity(self):
        return self.__stock_quantity
    
    def set_stock_quantity(self, quantity):
        self.stock_quantity = quantity
    
    @abstractmethod
    def import_stock(self, quantity):
        pass

    @abstractmethod    
    def export_stock(self, quantity):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseProduct):
            return NotImplemented
        
        return(self.stock_quantity + other.stock_quantity)
    
    def __lt__(self, other):
        if not isinstance(other, BaseProduct):  
            return NotImplemented
        
        return (self.stock_quantity < other.stock_quantity)
    
    @staticmethod
    def validate_product_code(product_code):
        return(len(product_code) == 10 and product_code[0].isalpha())
    
    @classmethod
    def update_warehouse_name(cls, new_name):
        cls.warehouse_name = new_name


class ColdStorageProduct(BaseProduct):
    def __init__(self, product_code, product_name, required_temperature,stock_quantity = 0):
        super().__init__(product_code, product_name, stock_quantity)
        self.required_temperature = required_temperature

    def import_stock(self, quantity):
        self.set_stock_quantity(self.__stock_quantity + quantity)

    def export_stock(self, quantity):
        
        loss = quantity * 0.05
        total = quantity + loss

        if total > self.stock_quantity:
            raise ValueError("not enough stock")
        
        self.set_stock_quantity(self.stock_quantity - total)

    def apply_cooling_cost(self):
        return (self.stock_quantity * self.base_storage_fee)


class HazardousProduct(BaseProduct):
    def __init__(self, product_code, product_name, max_safety_limit , stock_quantity = 0):
        super().__init__(product_code, product_name, stock_quantity)
        self.max_safety_limit = (max_safety_limit)

    def import_stock(self, quantity):
        if (self.stock_quantity + quantity > self.max_safety_limit):
            raise ValueError("safety limit exceeded")
        
        self.set_stock_quantity =(self.stock_quantity + quantity)

    def export_stock(self, quantity):
        
        if quantity > self.stock_quantity:
            raise ValueError("not enough stock")
        
        self.set_stock_quantity(self.stock_quantity - quantity)

class HybridPremiumProduct(HazardousProduct, ColdStorageProduct):
    def __init__(self, product_code, product_name, max_safety_limit, required_temperature ,stock_quantity=0):
        BaseProduct.__init__(self, product_code, product_name, stock_quantity)

        self.max_safety_limit = max_safety_limit

        self.required_temperature = required_temperature

        def import_stock(self, quantity):
            HazardousProduct.import_stock(self, quantity)

        def export_stock(self, quantity):
            ColdStorageProduct.export_stock(self, quantity)
