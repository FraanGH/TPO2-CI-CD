"""
Sistema de Descuentos
=====================

Módulo que implementa la lógica de negocio para el cálculo de descuentos
sobre el precio final de una compra, en base al tipo de cliente y el monto
de la operación.

Reglas de negocio:
------------------
- Cliente REGULAR:
    * 0%   si el monto es menor a $1.000
    * 5%   si el monto está entre $1.000 y $5.000
    * 10%  si el monto es mayor a $5.000
- Cliente PREMIUM:
    * 10%  si el monto es menor a $5.000
    * 15%  si el monto es mayor o igual a $5.000
- Cliente VIP:
    * 20%  siempre (sin importar el monto)

Restricciones:
--------------
- El monto debe ser numérico y >= 0.
- El descuento máximo permitido es del 50% (regla de seguridad).
- El tipo de cliente debe ser uno de los definidos en CustomerType.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Union

# Constantes de negocio
MAX_DISCOUNT_PERCENT = 50.0
DECIMAL_PRECISION = 2


class CustomerType(str, Enum):
    """Tipos de cliente soportados por el sistema."""
    REGULAR = "regular"
    PREMIUM = "premium"
    VIP = "vip"


class InvalidAmountError(ValueError):
    """Se lanza cuando el monto es inválido (negativo o no numérico)."""


class InvalidCustomerTypeError(ValueError):
    """Se lanza cuando el tipo de cliente no es válido."""


@dataclass(frozen=True)
class DiscountResult:
    """Resultado del cálculo de un descuento."""
    original_amount: float
    customer_type: CustomerType
    discount_percent: float
    discount_amount: float
    final_amount: float

    def __str__(self) -> str:
        return (
            f"Cliente {self.customer_type.value.upper()} | "
            f"Monto original: ${self.original_amount:,.2f} | "
            f"Descuento: {self.discount_percent:.1f}% (-${self.discount_amount:,.2f}) | "
            f"Total: ${self.final_amount:,.2f}"
        )


class DiscountCalculator:
    """Calculadora de descuentos basada en tipo de cliente y monto."""

    @staticmethod
    def _validate_amount(amount: Union[int, float]) -> float:
        """Valida que el monto sea un número no negativo."""
        if isinstance(amount, bool) or not isinstance(amount, (int, float)):
            raise InvalidAmountError(
                f"El monto debe ser numérico, se recibió: {type(amount).__name__}"
            )
        if amount < 0:
            raise InvalidAmountError(
                f"El monto no puede ser negativo. Valor recibido: {amount}"
            )
        return float(amount)

    @staticmethod
    def _validate_customer_type(customer_type: Union[str, CustomerType]) -> CustomerType:
        """Valida y normaliza el tipo de cliente."""
        if isinstance(customer_type, CustomerType):
            return customer_type
        if isinstance(customer_type, str):
            try:
                return CustomerType(customer_type.lower().strip())
            except ValueError:
                pass
        valid = ", ".join(c.value for c in CustomerType)
        raise InvalidCustomerTypeError(
            f"Tipo de cliente inválido: '{customer_type}'. Valores válidos: {valid}"
        )

    @classmethod
    def get_discount_percent(
        cls,
        customer_type: Union[str, CustomerType],
        amount: Union[int, float],
    ) -> float:
        """Devuelve el porcentaje de descuento aplicable."""
        ctype = cls._validate_customer_type(customer_type)
        amt = cls._validate_amount(amount)

        if ctype == CustomerType.VIP:
            percent = 20.0
        elif ctype == CustomerType.PREMIUM:
            percent = 15.0 if amt >= 5000 else 10.0
        else:  # REGULAR
            if amt < 1000:
                percent = 0.0
            elif amt <= 5000:
                percent = 5.0
            else:
                percent = 10.0

        # Tope de seguridad: nunca superar el descuento máximo permitido
        return min(percent, MAX_DISCOUNT_PERCENT)

    @classmethod
    def apply_discount(
        cls,
        customer_type: Union[str, CustomerType],
        amount: Union[int, float],
    ) -> DiscountResult:
        """Calcula y devuelve el resultado completo del descuento."""
        ctype = cls._validate_customer_type(customer_type)
        amt = cls._validate_amount(amount)
        percent = cls.get_discount_percent(ctype, amt)

        discount_amount = round(amt * percent / 100.0, DECIMAL_PRECISION)
        final_amount = round(amt - discount_amount, DECIMAL_PRECISION)

        return DiscountResult(
            original_amount=round(amt, DECIMAL_PRECISION),
            customer_type=ctype,
            discount_percent=percent,
            discount_amount=discount_amount,
            final_amount=final_amount,
        )
