from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import create_engine, text

# 1. Inicializar la app
app = FastAPI()

# 2. Configurar CORS (Permite que React se comunique con esta API)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Permite cualquier origen (ideal para desarrollo local)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 3. Configuración de Base de Datos Local
# REEMPLAZA con tu usuario, contraseña y nombre de BD real
DATABASE_URL = "postgresql://postgres:1234567890@localhost:5432/roseamor"
engine = create_engine(DATABASE_URL)

# 4. Modelo de datos (Esquema de validación)
# Esto asegura que el backend reciba exactamente lo que espera
class OrderInput(BaseModel):
    order_id: str
    customer_id: str
    sku: str
    quantity: int
    unit_price: float
    order_date: str
    channel: str

# 5. El Endpoint POST para insertar el pedido
@app.post("/api/orders")
def create_order(order: OrderInput):
    try:
        # Preparamos la consulta SQL segura (evita inyección SQL)
        query = text("""
            INSERT INTO dsa.dsa_orders (order_id, customer_id, sku, quantity, unit_price, order_date, channel)
            VALUES (:order_id, :customer_id, :sku, :quantity, :unit_price, :order_date, :channel)
        """)
        
        # Abrimos conexión y ejecutamos
        with engine.begin() as conn:
            conn.execute(query, {
                "order_id": order.order_id,
                "customer_id": order.customer_id,
                "sku": order.sku,
                "quantity": order.quantity,
                "unit_price": order.unit_price,
                "order_date": order.order_date,
                "channel": order.channel
            })
            
        return {"status": "success", "message": f"Pedido {order.order_id} registrado exitosamente"}
        
    except Exception as e:
        # Si falla (ej. si el order_id ya existe o el cliente no existe)
        raise HTTPException(status_code=400, detail=f"Error al guardar en la BD: {str(e)}")