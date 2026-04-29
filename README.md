# TPO2 — Automatización de Pruebas y Pipeline CI/CD

Proyecto académico para la materia **Testing de Aplicaciones (UADE)**.
Implementa un **Sistema de Descuentos** en Python con tests automatizados
mediante **pytest** y un **pipeline CI/CD** configurado en **GitHub Actions**.

---

## Tabla de contenidos
1. [Estructura del proyecto](#estructura-del-proyecto)
2. [Requisitos](#requisitos)
3. [Instalación](#instalación)
4. [Ejecución de la aplicación](#ejecución-de-la-aplicación)
5. [Ejecución de los tests](#ejecución-de-los-tests)
6. [Reporte HTML](#reporte-html)
7. [Pipeline CI/CD](#pipeline-cicd)
8. [Reglas de negocio](#reglas-de-negocio)
9. [Casos de prueba](#casos-de-prueba)

---

## Estructura del proyecto

```
TPO2-CI-CD/
├── .github/
│   └── workflows/
│       └── ci.yml              # Pipeline de GitHub Actions
├── .vscode/                    # Configuración recomendada de VS Code
│   ├── extensions.json
│   ├── launch.json
│   └── settings.json
├── app/                        # Lógica de negocio
│   ├── __init__.py
│   └── discount.py             # Sistema de Descuentos
├── resources/                  # Datos de ejemplo
│   └── customers.json
├── test/                       # Tests automatizados
│   ├── __init__.py
│   └── test_discount.py
├── main.py                     # Punto de entrada
├── pytest.ini                  # Configuración de pytest
├── requirements.txt            # Dependencias
├── .gitignore
└── README.md
```

> Esta estructura respeta la consigna del TPO2: separación de
> responsabilidades (`main`, `app`, `test`, `resources`).

---

## Requisitos
- Python 3.11+
- `pip`

## Instalación

```bash
# 1) Clonar el repositorio
git clone <URL-del-repo>
cd TPO2-CI-CD

# 2) (Opcional) crear entorno virtual
python -m venv .venv
source .venv/bin/activate          # Linux / macOS
.venv\Scripts\activate             # Windows

# 3) Instalar dependencias
pip install -r requirements.txt
```

## Ejecución de la aplicación

```bash
python main.py
```

Procesa `resources/customers.json` y muestra el descuento aplicado a cada
cliente.

## Ejecución de los tests

```bash
pytest -v
```

## Reporte HTML

```bash
pytest --html=reports/test-report.html --self-contained-html
```

El archivo se guarda en `reports/test-report.html`.

## Pipeline CI/CD

El workflow `.github/workflows/ci.yml` se dispara automáticamente en cada
`push` o `pull_request` y ejecuta:

1. **Checkout** del repositorio.
2. **Setup** de Python 3.11.
3. **Instalación de dependencias** desde `requirements.txt`.
4. **Ejecución de tests** con `pytest` (con logs detallados).
5. **Generación de reporte HTML** mediante `pytest-html`.
6. **Publicación del artefacto** `pytest-html-report` (descargable desde
   la pestaña *Actions* de GitHub).

## Reglas de negocio

| Tipo cliente | Tramo de monto         | Descuento |
| ------------ | ---------------------- | --------- |
| REGULAR      | < $1.000               | 0 %       |
| REGULAR      | $1.000 – $5.000        | 5 %       |
| REGULAR      | > $5.000               | 10 %      |
| PREMIUM      | < $5.000               | 10 %      |
| PREMIUM      | ≥ $5.000               | 15 %      |
| VIP          | cualquier monto        | 20 %      |

## Casos de prueba

| # | Tipo          | Descripción                                                        | Resultado esperado                       |
|---|---------------|--------------------------------------------------------------------|------------------------------------------|
| 1 | Exitoso       | Cliente PREMIUM con monto $5.000                                   | 15 % de descuento → total $4.250         |
| 2 | Error         | Cliente REGULAR con monto negativo (-100)                          | Lanza `InvalidAmountError`               |
| 3 | Error         | Tipo de cliente desconocido (`"oro"`)                              | Lanza `InvalidCustomerTypeError`         |
| 4 | Edge case     | Cliente REGULAR con monto exacto $1.000 (frontera)                 | 5 % de descuento → total $950            |
| 5 | Edge case     | Monto $0 con cliente VIP                                           | Total final $0 sin error                 |
| 6 | Parametrizado | Tramos REGULAR/PREMIUM/VIP                                         | Porcentajes según reglas                 |

---

**Materia:** Testing de Aplicaciones — UADE
**Trabajo:** TPO2 - Automatización de pruebas y pipeline CI/CD
