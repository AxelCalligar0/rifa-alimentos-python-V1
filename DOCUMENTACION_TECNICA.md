# 🛠️ Documentación Técnica del Sistema de Rifa de Alimentos
### *Arquitectura, Esquema de Base de Datos, Especificación de API REST y Guía de Mantenimiento*

---

## 1. Visión General de la Arquitectura

El **Sistema de Gestión de Rifa de Alimentos** está diseñado bajo una arquitectura desacoplada Cliente-Servidor (Client-Server Architecture) de alto rendimiento y cero fricción de despliegue, combinando un backend reactivo en **Python** con un motor de almacenamiento local **SQLite** y un frontend web responsivo en **HTML5 / ES6 / Tailwind CSS**.

```mermaid
flowchart TD
    subgraph Frontend["Capa de Presentación (Frontend SPA)"]
        UI["Interfaz Web (HTML5 / Tailwind CSS / Lucide Icons)"]
        JS["Lógica de Cliente (app.js)"]
        UI <--> JS
    end

    subgraph Backend["Capa de Aplicación (Python Backend)"]
        SRV["ThreadingHTTPServer / FastAPI Engine"]
        ROUTER["Enrutador de Rutas & Despachador REST"]
        DBMOD["Módulo de Acceso a Datos (database.py)"]
        
        SRV --> ROUTER
        ROUTER --> DBMOD
    end

    subgraph Storage["Capa de Persistencia"]
        DB[("SQLite 3 Database (rifa.db)")]
        WAL["Write-Ahead Logging (WAL)"]
        DB <--> WAL
    end

    JS <== "HTTP / JSON REST API" ==> SRV
    DBMOD <== "Driver Nativo sqlite3" ==> DB
```

---

## 2. Pila Tecnológica (Tech Stack)

| Capa | Componente | Descripción |
| :--- | :--- | :--- |
| **Backend Principal** | Python 3.8+ (Librería Estándar) | `http.server.ThreadingHTTPServer`, `sqlite3`, `json`, `urllib.parse`. Cero dependencias externas requeridas. |
| **Backend Opcional** | FastAPI + Uvicorn | `fastapi`, `uvicorn`, `pydantic` para entornos asíncronos y documentación OpenAPI interactiva (`/docs`). |
| **Base de Datos** | SQLite 3 (`rifa.db`) | Modo transaccional con integridad referencial (`PRAGMA foreign_keys = ON`). |
| **Frontend UI** | HTML5 Semántico + Tailwind CSS | Diseño responsivo para ordenadores de escritorio, tablets y dispositivos móviles. |
| **Librerías Cliente** | Lucide Icons, Canvas Confetti | Renderizado vectorial de iconos y efectos visuales de celebración en sorteos. |
| **Exportación** | CSV UTF-8 con BOM | Descarga directa compatible con Microsoft Excel en español (soporta tildes y caracteres especiales). |

---

## 3. Modelo de Datos y Esquema SQLite

El archivo de almacenamiento físico reside en `rifa.db` dentro del directorio del proyecto. Contiene 4 tablas relacionales:

```mermaid
erDiagram
    CONFIGURACION {
        string clave PK
        string valor
    }

    VENDEDORES ||--o{ TICKETS : "tiene asignados"
    VENDEDORES {
        integer id PK
        string nombre
        string telefono
        integer activo
        string fecha_creacion
    }

    TICKETS {
        integer numero PK
        integer vendedor_id FK
        string comprador_nombre
        string comprador_telefono
        string comprador_direccion
        string comprador_notas
        string estado_pago
        real monto_pagado
        string metodo_pago
        string fecha_limite_pago
        string fecha_pago
        string estado_entrega
        string responsable_entrega
        string fecha_entrega_programada
        string fecha_entrega_real
        string premio_asignado
        string updated_at
    }

    HISTORIAL_SORTEOS {
        integer id PK
        integer numero_ganador
        string premio
        string ganador_nombre
        string ganador_telefono
        string vendedor_nombre
        string fecha_sorteo
    }
```

### Definición DDL de Tablas

#### A. Tabla `configuracion`
Almacena parámetros globales de la rifa en pares clave-valor.
```sql
CREATE TABLE IF NOT EXISTS configuracion (
    clave TEXT PRIMARY KEY,
    valor TEXT NOT NULL
);
```

#### B. Tabla `vendedores`
Contiene la nómina de colaboradores o promotores de venta.
```sql
CREATE TABLE IF NOT EXISTS vendedores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    telefono TEXT,
    activo INTEGER DEFAULT 1,
    fecha_creacion TEXT DEFAULT (datetime('now', 'localtime'))
);
```

#### C. Tabla `tickets`
Entidad principal. Representa cada número de la rifa, su estado comercial y logístico.
```sql
CREATE TABLE IF NOT EXISTS tickets (
    numero INTEGER PRIMARY KEY,
    vendedor_id INTEGER,
    comprador_nombre TEXT,
    comprador_telefono TEXT,
    comprador_direccion TEXT,
    comprador_notas TEXT,
    estado_pago TEXT DEFAULT 'disponible',  -- 'disponible', 'pendiente', 'pagado', 'parcial'
    monto_pagado REAL DEFAULT 0,
    metodo_pago TEXT,                      -- 'efectivo', 'transferencia', 'tarjeta', etc.
    fecha_limite_pago TEXT,                -- 'YYYY-MM-DD'
    fecha_pago TEXT,                       -- 'YYYY-MM-DD' o timestamp
    estado_entrega TEXT DEFAULT 'no_aplica',-- 'no_aplica', 'pendiente', 'en_camino', 'entregado'
    responsable_entrega TEXT,
    fecha_entrega_programada TEXT,         -- 'YYYY-MM-DD'
    fecha_entrega_real TEXT,
    premio_asignado TEXT,
    updated_at TEXT DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (vendedor_id) REFERENCES vendedores(id) ON DELETE SET NULL
);
```

#### D. Tabla `historial_sorteos`
Registro inmutable de extracciones de números ganadores.
```sql
CREATE TABLE IF NOT EXISTS historial_sorteos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_ganador INTEGER NOT NULL,
    premio TEXT NOT NULL,
    ganador_nombre TEXT,
    ganador_telefono TEXT,
    vendedor_nombre TEXT,
    fecha_sorteo TEXT DEFAULT (datetime('now', 'localtime'))
);
```

---

## 4. Especificación Completa de la API REST

Todas las respuestas de datos retornan en formato `application/json` codificado en `UTF-8`.

### Configuración
- **`GET /api/config`**
  - **Descripción:** Obtiene los metadatos y valores globales de la rifa.
  - **Respuesta 200:**
    ```json
    {
      "nombre_rifa": "Gran Rifa de Canasta de Alimentos y Víveres",
      "precio_ticket": "1000",
      "total_tickets": "100",
      "fecha_sorteo": "2026-11-15",
      "lugar_entrega": "Sede Central o Entrega a Domicilio",
      "descripcion_premios": "1er Premio: Mega Canasta Familiar..."
    }
    ```
- **`POST /api/config`**
  - **Descripción:** Actualiza valores de configuración. Si `total_tickets` se incrementa, crea automáticamente los registros de tickets faltantes en estado `disponible`.
  - **Cuerpo (JSON):** Objeto clave-valor.

---

### Dashboard y Métricas
- **`GET /api/dashboard`**
  - **Descripción:** Calcula métricas agregadas en tiempo real.
  - **Respuesta 200:**
    ```json
    {
      "total": 100,
      "disponibles": 85,
      "vendidos": 15,
      "pagados": 10,
      "pendientes": 4,
      "parciales": 1,
      "recaudado": 10500.0,
      "porCobrar": 4500.0,
      "metaEsperada": 100000.0,
      "entregados": 0,
      "pendientesEntrega": 1,
      "morosos": [ ... ],
      "config": { ... }
    }
    ```

---

### Gestión de Tickets
- **`GET /api/tickets`**
  - **Parámetros de consulta (Query Params):**
    - `estado` (`todos`, `disponible`, `pagado`, `pendiente`, `parcial`)
    - `vendedor_id` (`todos`, `sin_asignar`, o ID numérico)
    - `entrega` (`todos`, `pendiente`, `en_camino`, `entregado`)
    - `q` (Término de búsqueda textual por número, comprador o vendedor)
  - **Respuesta 200:** Array de objetos de tickets con datos del vendedor asociado (`JOIN vendedores`).

- **`GET /api/tickets/{numero}`**
  - **Descripción:** Obtiene la ficha completa de un ticket individual.

- **`PUT /api/tickets/{numero}`**
  - **Descripción:** Actualiza los datos de compra, pago o logística de un ticket.
  - **Cuerpo (JSON):**
    ```json
    {
      "vendedor_id": 2,
      "comprador_nombre": "Carlos López",
      "comprador_telefono": "+5491122334455",
      "comprador_direccion": "Av. San Martín 1234",
      "estado_pago": "pagado",
      "monto_pagado": 1000,
      "metodo_pago": "efectivo",
      "fecha_limite_pago": "2026-11-10",
      "estado_entrega": "no_aplica",
      "responsable_entrega": null,
      "fecha_entrega_programada": null
    }
    ```

- **`POST /api/tickets/{numero}/liberar`**
  - **Descripción:** Restablece un ticket a estado `disponible`, poniendo el saldo en 0 y desvinculando al comprador.

- **`POST /api/tickets/asignar-rango`**
  - **Descripción:** Asigna en lote un intervalo contiguo de números a un vendedor.
  - **Cuerpo (JSON):**
    ```json
    {
      "desde": 1,
      "hasta": 25,
      "vendedor_id": 1
    }
    ```

---

### Vendedores
- **`GET /api/vendedores`**
  - **Descripción:** Retorna la lista de vendedores calculando en tiempo real: tickets asignados, tickets vendidos, dinero cobrado en mano y dinero por rendir.
- **`POST /api/vendedores`**
  - **Cuerpo (JSON):** `{"nombre": "Nombre Vendedor", "telefono": "123456"}`
- **`DELETE /api/vendedores/{id}`**
  - **Descripción:** Elimina el vendedor y desvincula sus tickets (`vendedor_id = NULL`).

---

### Sorteo Transparente
- **`GET /api/sorteo/candidatos`**
  - **Descripción:** Filtra y entrega únicamente los tickets con `estado_pago = 'pagado'`.
- **`POST /api/sorteo/realizar`**
  - **Cuerpo (JSON):**
    ```json
    {
      "numero": 42,
      "premio": "Canasta Familiar Mega",
      "responsable_entrega": "Carlos",
      "fecha_entrega_programada": "2026-11-16"
    }
    ```
  - **Acción:** Registra el ganador en `historial_sorteos`, asigna `premio_asignado` en `tickets` y cambia su estado de entrega a `pendiente`.
- **`GET /api/sorteo/historial`**
  - **Descripción:** Historial cronológico inverso de sorteos completados.

---

### Exportación
- **`GET /api/export/csv`**
  - **Cabeceras:** `Content-Type: text/csv; charset=utf-8` y `Content-Disposition: attachment; filename="control_rifa_alimentos.csv"`
  - **Formato:** CSV delimitado por comas con Byte Order Mark (BOM UTF-8 `\uFEFF`) para compatibilidad directa con Microsoft Excel.

---

## 5. Manejo de Concurrencia y Bloqueos de Archivo

1. **Servidor Multi-Hilo:** El archivo `server.py` utiliza `ThreadingHTTPServer`, lo que permite despachar peticiones de múltiples clientes simultáneamente en hilos separados sin bloquear el bucle de eventos.
2. **Conexiones SQLite Aisladas:** Cada llamada a base de datos en `database.py` abre y cierra su propia conexión (`get_db_connection()`), asegurando que las operaciones transaccionales liberen los bloqueos de escritura inmediatamente.
3. **Journal Mode:** Se recomienda mantener habilitado WAL mode (`PRAGMA journal_mode = WAL;`) para permitir lecturas concurrentes sin bloquear escrituras.

---

## 6. Estrategia de Copias de Seguridad (Backups)

La base de datos SQLite está autocontenida en el archivo:
```
C:\Users\WooMi\.gemini\antigravity\scratch\rifa-alimentos-python\rifa.db
```

### Procedimiento de Respaldo:
Para realizar un respaldo completo de la rifa (ventas, pagos, compradores e historial):
1. Copiar el archivo `rifa.db` a una memoria USB, carpeta de Google Drive / Dropbox o disco secundario.
2. **Restauración:** Para restaurar un respaldo, simplemente sobrescribir el archivo `rifa.db` con la copia de seguridad mientras el servidor esté detenido.

---

## 7. Despliegue en Red Local (Acceso desde Teléfonos Móviles)

Si deseas que varios colaboradores usen el sistema desde sus celulares conectados al mismo Wi-Fi:

1. Averigua la dirección IP de tu computadora en la red local (ejecuta `ipconfig` en PowerShell; ej: `192.168.1.45`).
2. El servidor ya está configurado para escuchar en todas las interfaces (`0.0.0.0` / `''`).
3. En el navegador del celular (conectado al mismo Wi-Fi), ingresa a:  
   `http://192.168.1.45:8000`
4. Asegúrate de permitir el puerto `8000` en el Firewall de Windows si el teléfono no conecta inicialmente.
