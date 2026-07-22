import re


def validar_texto(raw: str, campo: str, min_len: int = 2, max_len: int = 200,
                  no_numeric: bool = True, required: bool = True) -> tuple[bool, str, list[str]]:
    errores = []
    valor = (raw or "").strip()
    if required and not valor:
        errores.append(f"El campo '{campo}' es obligatorio.")
        return False, "", errores
    if not required and not valor:
        return True, "", []
    if len(valor) < min_len:
        errores.append(f"El campo '{campo}' debe tener al menos {min_len} caracter(es).")
    if len(valor) > max_len:
        errores.append(f"El campo '{campo}' debe tener máximo {max_len} caracter(es).")
    if no_numeric and valor.isdigit():
        errores.append(f"El campo '{campo}' no puede contener solo números.")
    return len(errores) == 0, valor, errores


def validar_entero(raw: str, campo: str, min_val: int = 0,
                   permitir_cero: bool = True) -> tuple[bool, int | None, list[str]]:
    errores = []
    raw = (raw or "").strip()
    if not raw:
        errores.append(f"El campo '{campo}' es obligatorio.")
        return False, None, errores
    if "." in raw or "," in raw:
        errores.append(f"El campo '{campo}' no acepta decimales.")
        return False, None, errores
    if raw.startswith("-"):
        errores.append(f"El campo '{campo}' no puede ser negativo.")
        return False, None, errores
    try:
        valor = int(raw)
    except (ValueError, TypeError):
        errores.append(f"El campo '{campo}' debe ser un número entero válido.")
        return False, None, errores
    if not permitir_cero and valor <= 0:
        errores.append(f"El campo '{campo}' debe ser mayor a 0.")
        return False, valor, errores
    if permitir_cero and valor < 0:
        errores.append(f"El campo '{campo}' no puede ser negativo.")
        return False, valor, errores
    return True, valor, []


def validar_entero_positivo(raw: str, campo: str) -> tuple[bool, int | None, list[str]]:
    return validar_entero(raw, campo, permitir_cero=False)


def validar_decimal(raw: str, campo: str, min_val: float = 0.0,
                    permitir_cero: bool = True) -> tuple[bool, float | None, list[str]]:
    errores = []
    raw = (raw or "").strip()
    if not raw:
        errores.append(f"El campo '{campo}' es obligatorio.")
        return False, None, errores
    if raw.startswith("-"):
        errores.append(f"El campo '{campo}' no puede ser negativo.")
        return False, None, errores
    try:
        valor = float(raw)
    except (ValueError, TypeError):
        errores.append(f"El campo '{campo}' debe ser un número válido.")
        return False, None, errores
    if not permitir_cero and valor <= 0:
        errores.append(f"El campo '{campo}' debe ser mayor a 0.")
        return False, valor, errores
    if permitir_cero and valor < 0:
        errores.append(f"El campo '{campo}' no puede ser negativo.")
        return False, valor, errores
    return True, valor, []


def validar_decimal_positivo(raw: str, campo: str) -> tuple[bool, float | None, list[str]]:
    return validar_decimal(raw, campo, permitir_cero=False)


def validar_porcentaje(raw: str, campo: str) -> tuple[bool, float | None, list[str]]:
    errores = []
    raw = (raw or "").strip()
    if not raw:
        errores.append(f"El campo '{campo}' es obligatorio.")
        return False, None, errores
    try:
        valor = float(raw)
    except (ValueError, TypeError):
        errores.append(f"El campo '{campo}' debe ser un número válido.")
        return False, None, errores
    if valor < 0 or valor > 100:
        errores.append(f"El campo '{campo}' debe estar entre 0% y 100%.")
        return False, valor, errores
    return True, valor, []


def validar_fecha(raw: str, campo: str, required: bool = False) -> tuple[bool, str, list[str]]:
    errores = []
    valor = (raw or "").strip()
    if not valor:
        if required:
            errores.append(f"El campo '{campo}' es obligatorio.")
            return False, "", errores
        return True, "", []
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", valor):
        errores.append(f"El campo '{campo}' debe tener formato YYYY-MM-DD.")
        return False, valor, errores
    return True, valor, []


def armar_mensaje_error(errores_campos: list[str], globales: list[str] | None = None) -> str | None:
    todos = (globales or []) + errores_campos
    if not todos:
        return None
    return " ".join(todos[:5])
