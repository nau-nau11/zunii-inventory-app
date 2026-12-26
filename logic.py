from datetime import datetime, timedelta
from database import get_connection

PREFIJOS_CORTE = {
    "Bootcut": "B",
    "Flare": "F",
    "Skinny": "SK",
    "Slim": "SL",
    "Straight": "ST",
    "Short": "SH",
    "Falda": "FK"
}

def obtener_categoria_tiro(tiro_cm: float) -> str:
    if tiro_cm <= 17.0:
        return "Ultra Low-Rise"
    elif 18.0 <= tiro_cm <= 21.0:
        return "Low-Rise"
    elif 22.0 <= tiro_cm <= 24.0:
        return "Mid-Rise"
    else:
        return "High-Rise"

def estimar_talla(cintura_plano_cm: float) -> str:
    contorno = cintura_plano_cm * 2
    if contorno < 68:
        return "32 / XS"
    elif contorno < 72:
        return "34 / S"
    elif contorno < 76:
        return "36 / S-M"
    elif contorno < 80:
        return "38 / M"
    elif contorno < 84:
        return "40 / L"
    else:
        return "42+ / XL"

def generar_siguiente_codigo(corte: str) -> str:
    prefijo = PREFIJOS_CORTE.get(corte, "Z")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT codigo FROM jeans WHERE tipo_corte = ?", (corte,))
    registros = cursor.fetchall()
    conn.close()
    
    max_num = 0
    for reg in registros:
        num_str = ''.join(filter(str.isdigit, reg['codigo']))
        if num_str:
            max_num = max(max_num, int(num_str))
            
    return f"{prefijo}{max_num + 1:03d}"

def verificar_reservas_expiradas() -> int:
    hace_10_min = datetime.now() - timedelta(minutes=10)
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE jeans 
        SET estado = 'Disponible', reservado_at = NULL, comprador_ig = NULL
        WHERE estado = 'Reservado' AND reservado_at <= ?
    """, (hace_10_min.strftime("%Y-%m-%d %H:%M:%S"),))
    liberados = cursor.rowcount
    conn.commit()
    conn.close()
    return liberados