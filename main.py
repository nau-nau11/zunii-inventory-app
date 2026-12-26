import os
import shutil
from fastapi import FastAPI, HTTPException, Request, Form, File, UploadFile, Header, Depends
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from database import get_connection, init_db
from logic import (
    obtener_categoria_tiro,
    estimar_talla,
    generar_siguiente_codigo,
    verificar_reservas_expiradas
)

app = FastAPI(title="Zunii Archive API & Dashboard")

# Cambia esta clave por tu contraseña secreta
CLAVE_MAESTRA = "anto2003"

UPLOAD_DIR = "static/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")
init_db()

def verificar_acceso(x_zunii_key: Optional[str] = Header(None)):
    if x_zunii_key != CLAVE_MAESTRA:
        raise HTTPException(status_code=401, detail="Clave incorrecta o acceso no autorizado")

class StatusUpdate(BaseModel):
    estado: str
    comprador_ig: Optional[str] = None

@app.get("/", response_class=HTMLResponse)
async def serve_dashboard(request: Request):
    verificar_reservas_expiradas()
    return templates.TemplateResponse(request=request, name="index.html")

@app.get("/api/jeans", dependencies=[Depends(verificar_acceso)])
def listar_jeans():
    verificar_reservas_expiradas()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM jeans ORDER BY id DESC")
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows

@app.get("/api/next-code/{corte}", dependencies=[Depends(verificar_acceso)])
def obtener_codigo_sugerido(corte: str):
    return {"codigo": generar_siguiente_codigo(corte)}

@app.post("/api/jeans", dependencies=[Depends(verificar_acceso)])
async def crear_jean(
    codigo: str = Form(...),
    tipo_corte: str = Form(...),
    marca_origen: str = Form(...),
    cintura_plano_cm: float = Form(...),
    tiro_cm: float = Form(...),
    tiro_atras_cm: float = Form(0.0),
    cadera_plano_cm: float = Form(...),
    largo_inseam_cm: float = Form(...),
    basta_cm: float = Form(0.0),
    talla_manual: str = Form(""),
    elasticidad: str = Form("Rígida"),
    costo_inversion: int = Form(0),
    precio: int = Form(...),
    detalles: str = Form(""),
    estado: str = Form("Disponible"),
    fecha_movimiento: str = Form(...),
    imagen: Optional[UploadFile] = File(None)
):
    codigo_final = codigo.strip().upper() if codigo else generar_siguiente_codigo(tipo_corte)
    categoria_tiro = obtener_categoria_tiro(tiro_cm)
    talla_final = talla_manual.strip() if talla_manual.strip() else estimar_talla(cintura_plano_cm)
    reservado_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S") if estado == "Reservado" else None

    imagen_url = None
    if imagen and imagen.filename:
        ext = os.path.splitext(imagen.filename)[1].lower()
        nombre_archivo = f"{codigo_final}_{int(datetime.now().timestamp())}{ext}"
        ruta_destino = os.path.join(UPLOAD_DIR, nombre_archivo)
        with open(ruta_destino, "wb") as buffer:
            shutil.copyfileobj(imagen.file, buffer)
        imagen_url = f"/static/uploads/{nombre_archivo}"

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO jeans (
                codigo, tipo_corte, marca_origen, cintura_plano_cm, tiro_cm,
                tiro_atras_cm, cadera_plano_cm, largo_inseam_cm, basta_cm,
                categoria_tiro, talla_sugerida, elasticidad, costo_inversion,
                precio, detalles, imagen_url, estado, reservado_at, fecha_movimiento
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            codigo_final, tipo_corte, marca_origen, cintura_plano_cm,
            tiro_cm, tiro_atras_cm, cadera_plano_cm, largo_inseam_cm, basta_cm,
            categoria_tiro, talla_final, elasticidad, costo_inversion,
            precio, detalles, imagen_url, estado, reservado_at, fecha_movimiento
        ))
        conn.commit()
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=f"Error al guardar: {str(e)}")
    
    conn.close()
    return {"mensaje": "Prenda registrada", "codigo": codigo_final, "imagen_url": imagen_url}

@app.patch("/api/jeans/{codigo}/estado", dependencies=[Depends(verificar_acceso)])
def actualizar_estado(codigo: str, data: StatusUpdate):
    conn = get_connection()
    cursor = conn.cursor()
    reservado_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S") if data.estado == "Reservado" else None
    cursor.execute("""
        UPDATE jeans 
        SET estado = ?, reservado_at = ?, comprador_ig = ?
        WHERE codigo = ?
    """, (data.estado, reservado_at, data.comprador_ig, codigo))
    conn.commit()
    conn.close()
    return {"mensaje": f"Estado actualizado a {data.estado}"}