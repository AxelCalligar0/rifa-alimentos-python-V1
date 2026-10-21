import os
from fastapi import FastAPI, HTTPException, Query, Response
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, PlainTextResponse
from pydantic import BaseModel
from typing import Optional, Any, Dict
import database

app = FastAPI(title="Sistema de Gestión de Rifa de Alimentos", version="1.0.0")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PUBLIC_DIR = os.path.join(BASE_DIR, 'public')

# Inicializar Base de Datos SQLite
database.init_db()

# Modelos Pydantic
class ConfigUpdate(BaseModel):
    nombre_rifa: Optional[str] = None
    precio_ticket: Optional[str] = None
    total_tickets: Optional[str] = None
    fecha_sorteo: Optional[str] = None
    lugar_entrega: Optional[str] = None
    descripcion_premios: Optional[str] = None

class TicketUpdate(BaseModel):
    vendedor_id: Optional[Any] = None
    comprador_nombre: Optional[str] = None
    comprador_telefono: Optional[str] = None
    comprador_direccion: Optional[str] = None
    comprador_notas: Optional[str] = None
    estado_pago: Optional[str] = 'disponible'
    monto_pagado: Optional[float] = 0.0
    metodo_pago: Optional[str] = None
    fecha_limite_pago: Optional[str] = None
    fecha_pago: Optional[str] = None
    estado_entrega: Optional[str] = 'no_aplica'
    responsable_entrega: Optional[str] = None
    fecha_entrega_programada: Optional[str] = None
    fecha_entrega_real: Optional[str] = None
    premio_asignado: Optional[str] = None

class RangoAssign(BaseModel):
    desde: int
    hasta: int
    vendedor_id: Optional[Any] = None

class VendedorCreate(BaseModel):
    nombre: str
    telefono: Optional[str] = None

class SorteoCreate(BaseModel):
    numero: int
    premio: Optional[str] = 'Premio Principal de Alimentos'
    responsable_entrega: Optional[str] = None
    fecha_entrega_programada: Optional[str] = None

# Rutas API
@app.get("/api/config")
def get_config():
    return database.get_config()

@app.post("/api/config")
def save_config(config: Dict[str, Any]):
    database.save_config(config)
    return {"success": True, "message": "Configuración guardada"}

@app.get("/api/dashboard")
def get_dashboard():
    return database.get_dashboard()

@app.get("/api/tickets")
def get_tickets(
    estado: Optional[str] = 'todos',
    vendedor_id: Optional[str] = 'todos',
    entrega: Optional[str] = 'todos',
    q: Optional[str] = None
):
    return database.get_tickets(estado, vendedor_id, entrega, q)

@app.get("/api/tickets/{numero}")
def get_ticket(numero: int):
    t = database.get_ticket(numero)
    if not t:
        raise HTTPException(status_code=404, detail="Ticket no encontrado")
    return t

@app.put("/api/tickets/{numero}")
def update_ticket(numero: int, ticket: TicketUpdate):
    database.update_ticket(numero, ticket.model_dump())
    return {"success": True, "message": f"Ticket #{numero} actualizado"}

@app.post("/api/tickets/{numero}/liberar")
def liberar_ticket(numero: int):
    database.liberar_ticket(numero)
    return {"success": True, "message": f"Ticket #{numero} liberado"}

@app.post("/api/tickets/asignar-rango")
def asignar_rango(rango: RangoAssign):
    modificados = database.asignar_rango(rango.desde, rango.hasta, rango.vendedor_id)
    return {"success": True, "modificados": modificados}

@app.get("/api/vendedores")
def get_vendedores():
    return database.get_vendedores()

@app.post("/api/vendedores")
def add_vendedor(v: VendedorCreate):
    v_id = database.add_vendedor(v.nombre, v.telefono)
    return {"success": True, "id": v_id}

@app.delete("/api/vendedores/{id}")
def delete_vendedor(id: int):
    database.delete_vendedor(id)
    return {"success": True, "message": "Vendedor eliminado"}

@app.get("/api/sorteo/candidatos")
def get_candidatos_sorteo():
    return database.get_candidatos_sorteo()

@app.post("/api/sorteo/realizar")
def realizar_sorteo(sorteo: SorteoCreate):
    ganador = database.registrar_ganador(
        sorteo.numero,
        sorteo.premio,
        sorteo.responsable_entrega,
        sorteo.fecha_entrega_programada
    )
    if not ganador:
        raise HTTPException(status_code=404, detail="Ticket no encontrado")
    return {"success": True, "ganador": ganador}

@app.get("/api/sorteo/historial")
def get_historial_sorteos():
    return database.get_historial_sorteos()

@app.get("/api/export/csv")
def export_csv():
    csv_text = database.export_csv()
    return Response(
        content=csv_text.encode('utf-8'),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="control_rifa_alimentos.csv"'}
    )

# Servir archivos estáticos del frontend
if os.path.exists(PUBLIC_DIR):
    app.mount("/", StaticFiles(directory=PUBLIC_DIR, html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("fastapi_app:app", host="0.0.0.0", port=8000, reload=True)
