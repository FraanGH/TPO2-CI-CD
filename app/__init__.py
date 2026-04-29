"""
Paquete app: contiene la lógica de negocio del Sistema de Descuentos.
"""
from app.discount import DiscountCalculator, CustomerType, InvalidAmountError, InvalidCustomerTypeError

__all__ = [
    "DiscountCalculator",
    "CustomerType",
    "InvalidAmountError",
    "InvalidCustomerTypeError",
]
