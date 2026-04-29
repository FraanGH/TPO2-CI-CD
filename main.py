"""
Punto de entrada principal del Sistema de Descuentos.

Este script lee un archivo JSON con clientes y compras de ejemplo desde
la carpeta `resources/` y aplica el cálculo de descuentos a cada uno
mostrando el resultado por consola.

Ejecutar:
    python main.py
"""
from __future__ import annotations

import json
from pathlib import Path

from app import DiscountCalculator, InvalidAmountError, InvalidCustomerTypeError

RESOURCES_PATH = Path(__file__).parent / "resources" / "customers.json"


def load_sample_data(path: Path = RESOURCES_PATH) -> list[dict]:
    """Carga los datos de muestra desde el archivo JSON."""
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def main() -> None:
    """Función principal: procesa cada compra y muestra el resultado."""
    print("=" * 70)
    print("  SISTEMA DE DESCUENTOS - TPO2 - CI/CD")
    print("=" * 70)

    sample_data = load_sample_data()

    for entry in sample_data:
        customer = entry.get("customer", "??")
        ctype = entry.get("type", "")
        amount = entry.get("amount", 0)
        try:
            result = DiscountCalculator.apply_discount(ctype, amount)
            print(f"\n>> {customer}")
            print(f"   {result}")
        except (InvalidAmountError, InvalidCustomerTypeError) as exc:
            print(f"\n>> {customer}")
            print(f"   ERROR: {exc}")

    print("\n" + "=" * 70)
    print("  Procesamiento finalizado")
    print("=" * 70)


if __name__ == "__main__":
    main()
