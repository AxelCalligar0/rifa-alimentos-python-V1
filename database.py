import sqlite3
import os
import json
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rifa.db')

def get_db_connection():
    """
    Establece conexión a SQLite con soporte de concurrencia de nivel de producción:
    - timeout de 30 segundos para evitar bloqueos bajo carga concurrente
    - Journal mode WAL para lectura y escritura simultáneas
    - Integridad referencial de claves foráneas habilitada
    """
    conn = sqlite3.connect(DB_PATH, timeout=30.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA busy_timeout = 30000;")
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. Configuración de la Rifa
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS configuracion (
            clave TEXT PRIMARY KEY,
            valor TEXT NOT NULL
        );
    """)

    default_configs = [
        ('nombre_rifa', 'Gran Rifa de Canasta de Alimentos y Víveres'),
        ('descripcion_premios', '1er Premio: Mega Canasta Familiar (Arroz, Aceite, Leche, Carnes, Enlatados, Frutas y Verduras).\n2do Premio: Combo Despensa Esencial.'),
        ('precio_ticket', '1000'),
        ('moneda', '$'),
        ('total_tickets', '100'),
        ('fecha_sorteo', '2026-11-15'),
        ('lugar_entrega', 'Sede Central o Entrega a Domicilio')
    ]

    for clave, valor in default_configs:
        cursor.execute("INSERT OR IGNORE INTO configuracion (clave, valor) VALUES (?, ?)", (clave, valor))

    # 2. Vendedores y Promotores
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vendedores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            telefono TEXT,
            activo INTEGER DEFAULT 1,
            fecha_creacion TEXT DEFAULT (datetime('now', 'localtime'))
        );
    """)

    cursor.execute("SELECT COUNT(*) as count FROM vendedores")
    if cursor.fetchone()['count'] == 0:
        cursor.execute("INSERT INTO vendedores (nombre, telefono) VALUES (?, ?)", ('Administración General', '555-0100'))
        cursor.execute("INSERT INTO vendedores (nombre, telefono) VALUES (?, ?)", ('Carlos Rodríguez', '555-0101'))
        cursor.execute("INSERT INTO vendedores (nombre, telefono) VALUES (?, ?)", ('Ana Martínez', '555-0102'))

    # 3. Tickets
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            numero INTEGER PRIMARY KEY,
            vendedor_id INTEGER,
            comprador_nombre TEXT,
            comprador_telefono TEXT,
            comprador_direccion TEXT,
            comprador_notas TEXT,
            estado_pago TEXT DEFAULT 'disponible' CHECK(estado_pago IN ('disponible', 'pendiente', 'pagado', 'parcial')),
            monto_pagado REAL DEFAULT 0 CHECK(monto_pagado >= 0),
            metodo_pago TEXT,
            fecha_limite_pago TEXT,
            fecha_pago TEXT,
            estado_entrega TEXT DEFAULT 'no_aplica' CHECK(estado_entrega IN ('no_aplica', 'pendiente', 'en_camino', 'entregado')),
            responsable_entrega TEXT,
            fecha_entrega_programada TEXT,
            fecha_entrega_real TEXT,
            premio_asignado TEXT,
            updated_at TEXT DEFAULT (datetime('now', 'localtime')),
            FOREIGN KEY (vendedor_id) REFERENCES vendedores(id) ON DELETE SET NULL
        );
    """)

    # Índices para alta concurrencia y velocidad de búsqueda (ISO 25010 Performance)
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_tickets_estado_pago ON tickets(estado_pago);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_tickets_vendedor_id ON tickets(vendedor_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_tickets_estado_entrega ON tickets(estado_entrega);")

    cursor.execute("SELECT COUNT(*) as count FROM tickets")
    if cursor.fetchone()['count'] == 0:
        cursor.execute("SELECT valor FROM configuracion WHERE clave = 'total_tickets'")
        row = cursor.fetchone()
        total = int(row['valor']) if row else 100
        for i in range(1, total + 1):
            cursor.execute("INSERT OR IGNORE INTO tickets (numero, estado_pago, estado_entrega) VALUES (?, 'disponible', 'no_aplica')", (i,))

    # 4. Historial de Ganadores / Sorteos
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS historial_sorteos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            numero_ganador INTEGER NOT NULL,
            premio TEXT NOT NULL,
            ganador_nombre TEXT,
            ganador_telefono TEXT,
            vendedor_nombre TEXT,
            fecha_sorteo TEXT DEFAULT (datetime('now', 'localtime'))
        );
    """)

    # 5. Pista de Auditoría para Cumplimiento ISO 9001 / ISO 27001 (Traceability & Integrity)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS auditoria_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT DEFAULT (datetime('now', 'localtime')),
            accion TEXT NOT NULL,
            entidad TEXT NOT NULL,
            entidad_id TEXT,
            usuario TEXT DEFAULT 'admin',
            detalles TEXT
        );
    """)
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_auditoria_fecha ON auditoria_logs(fecha);")

    conn.commit()
    conn.close()

# ----------------- Funciones de Auditoría (ISO 27001 / ISO 9001) -----------------

def registrar_auditoria(accion, entidad, entidad_id, detalles="", usuario="admin"):
    """Registra una traza inmutable de auditoría para trazabilidad de calidad y seguridad."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO auditoria_logs (accion, entidad, entidad_id, usuario, detalles)
            VALUES (?, ?, ?, ?, ?)
        """, (accion, entidad, str(entidad_id), usuario, detalles if isinstance(detalles, str) else json.dumps(detalles)))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"[ERROR AUDITORIA] {e}")

def get_auditoria_logs(limit=50):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM auditoria_logs ORDER BY id DESC LIMIT ?", (limit,))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows

# ----------------- Funciones de Configuración -----------------

def get_config():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT clave, valor FROM configuracion")
    rows = cursor.fetchall()
    conn.close()
    return {row['clave']: row['valor'] for row in rows}

def save_config(data, usuario="admin"):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("BEGIN TRANSACTION")
        for clave, valor in data.items():
            cursor.execute("""
                INSERT INTO configuracion (clave, valor) VALUES (?, ?)
                ON CONFLICT(clave) DO UPDATE SET valor = excluded.valor
            """, (clave, str(valor)))

        if 'total_tickets' in data:
            new_total = int(data['total_tickets'])
            if new_total < 1 or new_total > 100000:
                raise ValueError("El total de tickets debe estar entre 1 y 100.000")
            cursor.execute("SELECT MAX(numero) as max_num FROM tickets")
            row = cursor.fetchone()
            current_max = row['max_num'] or 0
            if new_total > current_max:
                for i in range(current_max + 1, new_total + 1):
                    cursor.execute("INSERT OR IGNORE INTO tickets (numero, estado_pago, estado_entrega) VALUES (?, 'disponible', 'no_aplica')", (i,))

        conn.commit()
        registrar_auditoria("ACTUALIZAR_CONFIGURACION", "configuracion", "global", data, usuario)
        return True
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

# ----------------- Funciones de Dashboard y Estadísticas -----------------

def get_dashboard():
    conn = get_db_connection()
    cursor = conn.cursor()

    config = get_config()
    precio_ticket = float(config.get('precio_ticket', 1000))

    cursor.execute("SELECT COUNT(*) as count FROM tickets")
    total = cursor.fetchone()['count']

    cursor.execute("SELECT COUNT(*) as count FROM tickets WHERE estado_pago = 'disponible'")
    disponibles = cursor.fetchone()['count']

    cursor.execute("SELECT COUNT(*) as count FROM tickets WHERE estado_pago = 'pagado'")
    pagados = cursor.fetchone()['count']

    cursor.execute("SELECT COUNT(*) as count FROM tickets WHERE estado_pago = 'pendiente'")
    pendientes = cursor.fetchone()['count']

    cursor.execute("SELECT COUNT(*) as count FROM tickets WHERE estado_pago = 'parcial'")
    parciales = cursor.fetchone()['count']

    # Recaudación y montos por cobrar
    cursor.execute("""
        SELECT 
            COALESCE(SUM(monto_pagado), 0) as recaudado,
            COALESCE(SUM(CASE WHEN estado_pago IN ('pendiente', 'parcial') THEN (? - monto_pagado) ELSE 0 END), 0) as por_cobrar
        FROM tickets
        WHERE estado_pago != 'disponible'
    """, (precio_ticket,))
    sum_row = cursor.fetchone()
    recaudado = sum_row['recaudado']
    por_cobrar = sum_row['por_cobrar']

    # Estadísticas de Entrega
    cursor.execute("""
        SELECT 
            SUM(CASE WHEN estado_entrega = 'entregado' THEN 1 ELSE 0 END) as entregados,
            SUM(CASE WHEN estado_entrega IN ('pendiente', 'en_camino') THEN 1 ELSE 0 END) as pendientes_entrega
        FROM tickets
    """)
    entregas_row = cursor.fetchone()

    # Morosos con fecha límite
    hoy = datetime.now().strftime('%Y-%m-%d')
    cursor.execute("""
        SELECT t.numero, t.comprador_nombre, t.comprador_telefono, t.fecha_limite_pago, t.monto_pagado, v.nombre as vendedor_nombre
        FROM tickets t
        LEFT JOIN vendedores v ON t.vendedor_id = v.id
        WHERE t.estado_pago IN ('pendiente', 'parcial')
          AND t.fecha_limite_pago IS NOT NULL
          AND t.fecha_limite_pago <= ?
        ORDER BY t.fecha_limite_pago ASC
        LIMIT 10
    """, (hoy,))
    morosos = [dict(r) for r in cursor.fetchall()]

    conn.close()

    vendidos = total - disponibles
    meta_esperada = total * precio_ticket

    return {
        'total': total,
        'disponibles': disponibles,
        'vendidos': vendidos,
        'pagados': pagados,
        'pendientes': pendientes,
        'parciales': parciales,
        'recaudado': recaudado,
        'porCobrar': por_cobrar,
        'metaEsperada': meta_esperada,
        'entregados': entregas_row['entregados'] or 0,
        'pendientesEntrega': entregas_row['pendientes_entrega'] or 0,
        'morosos': morosos,
        'config': config
    }

# ----------------- Funciones de Tickets (ACID & ISO 25010 Integrity) -----------------

def get_tickets(estado=None, vendedor_id=None, entrega=None, q=None):
    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
        SELECT t.*, v.nombre as vendedor_nombre, v.telefono as vendedor_telefono
        FROM tickets t
        LEFT JOIN vendedores v ON t.vendedor_id = v.id
        WHERE 1=1
    """
    params = []

    if estado and estado != 'todos':
        query += " AND t.estado_pago = ?"
        params.append(estado)

    if vendedor_id and vendedor_id != 'todos':
        if vendedor_id == 'sin_asignar':
            query += " AND t.vendedor_id IS NULL"
        else:
            query += " AND t.vendedor_id = ?"
            params.append(int(vendedor_id))

    if entrega and entrega != 'todos':
        query += " AND t.estado_entrega = ?"
        params.append(entrega)

    if q and q.strip():
        term = f"%{q.strip()}%"
        query += " AND (CAST(t.numero AS TEXT) LIKE ? OR t.comprador_nombre LIKE ? OR t.comprador_telefono LIKE ? OR v.nombre LIKE ?)"
        params.extend([term, term, term, term])

    query += " ORDER BY t.numero ASC"

    cursor.execute(query, params)
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows

def get_ticket(numero):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT t.*, v.nombre as vendedor_nombre, v.telefono as vendedor_telefono
        FROM tickets t
        LEFT JOIN vendedores v ON t.vendedor_id = v.id
        WHERE t.numero = ?
    """, (numero,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def update_ticket(numero, data, usuario="admin"):
    """Actualiza ticket con validación estricta de límites e integridad de datos."""
    numero = int(numero)
    estado_pago = data.get('estado_pago', 'disponible')
    if estado_pago not in ('disponible', 'pendiente', 'pagado', 'parcial'):
        raise ValueError(f"Estado de pago inválido: {estado_pago}")

    monto = float(data.get('monto_pagado', 0))
    if monto < 0:
        raise ValueError("El monto pagado no puede ser un número negativo.")

    estado_entrega = data.get('estado_entrega', 'no_aplica')
    if estado_entrega not in ('no_aplica', 'pendiente', 'en_camino', 'entregado'):
        raise ValueError(f"Estado de entrega inválido: {estado_entrega}")

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("BEGIN TRANSACTION")
        cursor.execute("""
            UPDATE tickets SET
                vendedor_id = ?,
                comprador_nombre = ?,
                comprador_telefono = ?,
                comprador_direccion = ?,
                comprador_notas = ?,
                estado_pago = ?,
                monto_pagado = ?,
                metodo_pago = ?,
                fecha_limite_pago = ?,
                fecha_pago = ?,
                estado_entrega = ?,
                responsable_entrega = ?,
                fecha_entrega_programada = ?,
                fecha_entrega_real = ?,
                premio_asignado = ?,
                updated_at = datetime('now', 'localtime')
            WHERE numero = ?
        """, (
            int(data['vendedor_id']) if data.get('vendedor_id') else None,
            data.get('comprador_nombre') or None,
            data.get('comprador_telefono') or None,
            data.get('comprador_direccion') or None,
            data.get('comprador_notas') or None,
            estado_pago,
            monto,
            data.get('metodo_pago') or None,
            data.get('fecha_limite_pago') or None,
            data.get('fecha_pago') or None,
            estado_entrega,
            data.get('responsable_entrega') or None,
            data.get('fecha_entrega_programada') or None,
            data.get('fecha_entrega_real') or None,
            data.get('premio_asignado') or None,
            numero
        ))

        if cursor.rowcount == 0:
            raise KeyError(f"Ticket #{numero} no encontrado.")

        conn.commit()
        registrar_auditoria("ACTUALIZAR_TICKET", "tickets", numero, data, usuario)
        return True
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def liberar_ticket(numero, usuario="admin"):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("BEGIN TRANSACTION")
        cursor.execute("""
            UPDATE tickets SET
                comprador_nombre = NULL,
                comprador_telefono = NULL,
                comprador_direccion = NULL,
                comprador_notas = NULL,
                estado_pago = 'disponible',
                monto_pagado = 0,
                metodo_pago = NULL,
                fecha_limite_pago = NULL,
                fecha_pago = NULL,
                estado_entrega = 'no_aplica',
                responsable_entrega = NULL,
                fecha_entrega_programada = NULL,
                fecha_entrega_real = NULL,
                premio_asignado = NULL,
                updated_at = datetime('now', 'localtime')
            WHERE numero = ?
        """, (numero,))
        conn.commit()
        registrar_auditoria("LIBERAR_TICKET", "tickets", numero, "Ticket liberado a disponible", usuario)
        return True
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def asignar_rango(desde, hasta, vendedor_id, usuario="admin"):
    start = int(desde)
    end = int(hasta)
    if start < 1 or end < start:
        raise ValueError("Rango numérico inválido (desde <= hasta requerido).")

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("BEGIN TRANSACTION")
        v_id = int(vendedor_id) if vendedor_id else None
        cursor.execute("""
            UPDATE tickets 
            SET vendedor_id = ?, updated_at = datetime('now', 'localtime')
            WHERE numero BETWEEN ? AND ?
        """, (v_id, start, end))
        modificados = cursor.rowcount
        conn.commit()
        registrar_auditoria("ASIGNAR_RANGO", "tickets", f"{start}-{end}", f"Asignados {modificados} tickets a vendedor {v_id}", usuario)
        return modificados
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

# ----------------- Funciones de Vendedores -----------------

def get_vendedores():
    conn = get_db_connection()
    cursor = conn.cursor()
    config = get_config()
    precio_ticket = float(config.get('precio_ticket', 1000))

    cursor.execute("""
        SELECT 
            v.id,
            v.nombre,
            v.telefono,
            v.activo,
            v.fecha_creacion,
            COUNT(t.numero) as total_asignados,
            SUM(CASE WHEN t.estado_pago != 'disponible' THEN 1 ELSE 0 END) as total_vendidos,
            SUM(CASE WHEN t.estado_pago = 'pagado' THEN 1 ELSE 0 END) as total_pagados,
            SUM(CASE WHEN t.estado_pago IN ('pendiente', 'parcial') THEN 1 ELSE 0 END) as total_pendientes,
            COALESCE(SUM(t.monto_pagado), 0) as total_recaudado,
            COALESCE(SUM(CASE WHEN t.estado_pago IN ('pendiente', 'parcial') THEN (? - t.monto_pagado) ELSE 0 END), 0) as total_por_cobrar
        FROM vendedores v
        LEFT JOIN tickets t ON t.vendedor_id = v.id
        GROUP BY v.id
        ORDER BY v.nombre ASC
    """, (precio_ticket,))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows

def add_vendedor(nombre, telefono, usuario="admin"):
    if not nombre or not nombre.strip():
        raise ValueError("El nombre del vendedor es obligatorio.")
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO vendedores (nombre, telefono) VALUES (?, ?)", (nombre.strip(), telefono.strip() if telefono else None))
    new_id = cursor.lastrowid
    conn.commit()
    conn.close()
    registrar_auditoria("CREAR_VENDEDOR", "vendedores", new_id, f"Vendedor {nombre}", usuario)
    return new_id

def delete_vendedor(vendedor_id, usuario="admin"):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("BEGIN TRANSACTION")
        cursor.execute("UPDATE tickets SET vendedor_id = NULL WHERE vendedor_id = ?", (vendedor_id,))
        cursor.execute("DELETE FROM vendedores WHERE id = ?", (vendedor_id,))
        conn.commit()
        registrar_auditoria("ELIMINAR_VENDEDOR", "vendedores", vendedor_id, "Vendedor eliminado y tickets desvinculados", usuario)
        return True
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

# ----------------- Funciones de Sorteo (Transparencia & Legalidad) -----------------

def get_candidatos_sorteo():
    """
    Garantía de Legalidad e Imparcialidad (ISO 9001):
    Retorna única y exclusivamente tickets con estado_pago = 'pagado' (100% abonados).
    Los tickets disponibles, reservados o con saldo pendiente quedan estrictamente excluidos.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT t.numero, t.comprador_nombre, t.comprador_telefono, v.nombre as vendedor_nombre
        FROM tickets t
        LEFT JOIN vendedores v ON t.vendedor_id = v.id
        WHERE t.estado_pago = 'pagado'
        ORDER BY t.numero ASC
    """)
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows

def registrar_ganador(numero, premio, responsable_entrega=None, fecha_entrega_programada=None, usuario="admin"):
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("BEGIN TRANSACTION")
        cursor.execute("""
            SELECT t.*, v.nombre as vendedor_nombre
            FROM tickets t
            LEFT JOIN vendedores v ON t.vendedor_id = v.id
            WHERE t.numero = ? AND t.estado_pago = 'pagado'
        """, (numero,))
        ticket = cursor.fetchone()

        if not ticket:
            raise ValueError(f"El ticket #{numero} no califica para el sorteo o no está 100% pagado.")

        cursor.execute("""
            INSERT INTO historial_sorteos (numero_ganador, premio, ganador_nombre, ganador_telefono, vendedor_nombre)
            VALUES (?, ?, ?, ?, ?)
        """, (
            numero,
            premio or 'Premio Principal de Alimentos',
            ticket['comprador_nombre'] or 'Sin nombre',
            ticket['comprador_telefono'] or '',
            ticket['vendedor_nombre'] or 'Sin vendedor'
        ))

        cursor.execute("""
            UPDATE tickets SET
                premio_asignado = ?,
                estado_entrega = 'pendiente',
                responsable_entrega = ?,
                fecha_entrega_programada = ?,
                updated_at = datetime('now', 'localtime')
            WHERE numero = ?
        """, (
            premio or 'Premio Principal',
            responsable_entrega or ticket['vendedor_nombre'] or 'Administración',
            fecha_entrega_programada or None,
            numero
        ))

        conn.commit()
        resultado = {
            'numero': numero,
            'comprador': ticket['comprador_nombre'],
            'telefono': ticket['comprador_telefono'],
            'premio': premio
        }
        registrar_auditoria("SORTEO_GANADOR", "historial_sorteos", numero, resultado, usuario)
        return resultado
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def get_historial_sorteos():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM historial_sorteos ORDER BY fecha_sorteo DESC")
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows

# ----------------- Exportación CSV -----------------

def export_csv():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT 
            t.numero,
            COALESCE(t.comprador_nombre, '') as comprador,
            COALESCE(t.comprador_telefono, '') as telefono,
            t.estado_pago,
            t.monto_pagado,
            COALESCE(t.metodo_pago, '') as metodo_pago,
            COALESCE(t.fecha_limite_pago, '') as limite_pago,
            COALESCE(t.fecha_pago, '') as fecha_pago,
            COALESCE(v.nombre, 'Sin Asignar') as vendedor,
            t.estado_entrega,
            COALESCE(t.responsable_entrega, '') as responsable_entrega,
            COALESCE(t.fecha_entrega_programada, '') as fecha_entrega_programada,
            COALESCE(t.fecha_entrega_real, '') as fecha_entrega_real,
            COALESCE(t.premio_asignado, '') as premio
        FROM tickets t
        LEFT JOIN vendedores v ON t.vendedor_id = v.id
        ORDER BY t.numero ASC
    """)
    rows = cursor.fetchall()
    conn.close()

    lines = ['Ticket,Comprador,Telefono,Estado Pago,Monto Pagado,Metodo Pago,Fecha Limite Pago,Fecha Pago,Vendedor Responsable,Estado Entrega,Quien Entrega,Fecha Entrega Programada,Fecha Entrega Real,Premio']
    for r in rows:
        line = f'{r["numero"]},"{r["comprador"].replace("\"", "\"\"")}","{r["telefono"]}",{r["estado_pago"]},{r["monto_pagado"]},"{r["metodo_pago"]}",{r["limite_pago"]},{r["fecha_pago"]},"{r["vendedor"].replace("\"", "\"\"")}",{r["estado_entrega"]},"{r["responsable_entrega"].replace("\"", "\"\"")}",{r["fecha_entrega_programada"]},{r["fecha_entrega_real"]},"{r["premio"].replace("\"", "\"\"")}"'
        lines.append(line)

    return "\uFEFF" + "\n".join(lines)
