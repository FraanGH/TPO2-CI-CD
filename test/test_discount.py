"""
Tests automatizados para el Sistema de Descuentos
=================================================

Escenario de prueba (contexto):
-------------------------------
Validar el correcto funcionamiento del cálculo de descuentos para clientes
de distinto tipo (REGULAR, PREMIUM, VIP), garantizando que se cumplan las
reglas de negocio definidas y que el sistema reaccione adecuadamente ante
entradas inválidas y casos extremos.

Casos cubiertos (mínimo 3):
---------------------------
1. CASO EXITOSO: cliente PREMIUM con monto $5.000 -> 15% de descuento.
2. CASO DE ERROR: monto negativo lanza InvalidAmountError.
3. CASO BORDE (edge case): monto exactamente $1.000 para cliente REGULAR
   (frontera del tramo de descuento del 5%).

Adicionalmente se incluyen casos parametrizados para reforzar la cobertura
de las distintas reglas de negocio.
"""
import pytest

from app.discount import (
    CustomerType,
    DiscountCalculator,
    DiscountResult,
    InvalidAmountError,
    InvalidCustomerTypeError,
    MAX_DISCOUNT_PERCENT,
)


# ---------------------------------------------------------------------------
# CASO EXITOSO
# ---------------------------------------------------------------------------
class TestCasoExitoso:
    """Caso exitoso: el descuento se aplica correctamente sobre un cliente válido."""

    def test_premium_5000_aplica_15_por_ciento(self):
        """Premium con $5.000 debe recibir 15% (límite inferior de premium alto)."""
        result = DiscountCalculator.apply_discount("premium", 5000)

        assert isinstance(result, DiscountResult)
        assert result.customer_type == CustomerType.PREMIUM
        assert result.discount_percent == 15.0
        assert result.discount_amount == 750.0
        assert result.final_amount == 4250.0
        assert result.original_amount == 5000.0

    def test_vip_aplica_20_por_ciento_independiente_del_monto(self):
        """VIP siempre debe recibir 20% sin importar el monto."""
        result = DiscountCalculator.apply_discount(CustomerType.VIP, 1500.0)

        assert result.discount_percent == 20.0
        assert result.discount_amount == 300.0
        assert result.final_amount == 1200.0


# ---------------------------------------------------------------------------
# CASO DE ERROR
# ---------------------------------------------------------------------------
class TestCasoError:
    """Caso de error: entradas inválidas deben lanzar excepciones controladas."""

    def test_monto_negativo_lanza_invalid_amount_error(self):
        """Un monto negativo debe lanzar InvalidAmountError."""
        with pytest.raises(InvalidAmountError) as exc_info:
            DiscountCalculator.apply_discount("regular", -100)

        assert "negativo" in str(exc_info.value).lower()

    def test_tipo_cliente_desconocido_lanza_invalid_customer_type_error(self):
        """Un tipo de cliente desconocido debe lanzar InvalidCustomerTypeError."""
        with pytest.raises(InvalidCustomerTypeError):
            DiscountCalculator.apply_discount("oro", 1000)

    def test_monto_no_numerico_lanza_invalid_amount_error(self):
        """Un monto no numérico (string) debe lanzar InvalidAmountError."""
        with pytest.raises(InvalidAmountError):
            DiscountCalculator.apply_discount("vip", "mucha plata")  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# CASO BORDE (EDGE CASE)
# ---------------------------------------------------------------------------
class TestCasoBorde:
    """Casos borde: valores en los límites de las reglas de negocio."""

    def test_regular_monto_exacto_1000_aplica_5_por_ciento(self):
        """Regular con $1.000 (frontera) debe recibir 5%, no 0%."""
        result = DiscountCalculator.apply_discount("regular", 1000)

        assert result.discount_percent == 5.0
        assert result.discount_amount == 50.0
        assert result.final_amount == 950.0

    def test_regular_monto_999_99_aplica_0_por_ciento(self):
        """Justo por debajo del umbral, no debe aplicarse descuento."""
        result = DiscountCalculator.apply_discount("regular", 999.99)

        assert result.discount_percent == 0.0
        assert result.final_amount == 999.99

    def test_monto_cero_no_genera_error_y_total_es_cero(self):
        """Monto $0 es válido y genera un total final de $0."""
        result = DiscountCalculator.apply_discount("vip", 0)

        assert result.original_amount == 0.0
        assert result.discount_amount == 0.0
        assert result.final_amount == 0.0

    def test_descuento_no_supera_el_maximo_permitido(self):
        """El descuento aplicado nunca debe superar MAX_DISCOUNT_PERCENT."""
        # Con las reglas actuales 20% es el máximo, pero validamos la cota
        for ctype in CustomerType:
            percent = DiscountCalculator.get_discount_percent(ctype, 1_000_000)
            assert percent <= MAX_DISCOUNT_PERCENT


# ---------------------------------------------------------------------------
# CASOS PARAMETRIZADOS (cobertura adicional)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "ctype,amount,expected_percent",
    [
        ("regular", 500,    0.0),
        ("regular", 1000,   5.0),
        ("regular", 5000,   5.0),
        ("regular", 5001,   10.0),
        ("premium", 4999.99, 10.0),
        ("premium", 5000,   15.0),
        ("vip",     1,      20.0),
        ("vip",     999999, 20.0),
    ],
)
def test_porcentajes_segun_reglas_de_negocio(ctype, amount, expected_percent):
    """Verifica todos los tramos de las reglas de negocio."""
    assert DiscountCalculator.get_discount_percent(ctype, amount) == expected_percent


def test_normalizacion_de_string_de_tipo_cliente():
    """El tipo de cliente debe aceptar mayúsculas y espacios."""
    result = DiscountCalculator.apply_discount("  PREMIUM  ", 6000)
    assert result.customer_type == CustomerType.PREMIUM
    assert result.discount_percent == 15.0
