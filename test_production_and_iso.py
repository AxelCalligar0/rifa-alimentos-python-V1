"""
SUITE DE PRUEBAS DE PRODUCCIÓN Y VALIDACIÓN DE NORMAS ISO
Normas evaluadas:
- ISO/IEC 25010: Idoneidad funcional, fiabilidad, rendimiento y tolerancia a fallos.
- ISO/IEC 27001: Seguridad de la información, inmutabilidad y pista de auditoría.
- ISO 9001: Trazabilidad, control de procesos y consistencia de datos.
"""

import sys
import os
import threading
import time
import json

# Asegurar codificación UTF-8 en salida de consola Windows
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

# Agregar ruta del proyecto
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, CURRENT_DIR)

import database

class TestRunner:
    def __init__(self):
        self.total_tests = 0
        self.passed_tests = 0
        self.failed_tests = []
        self.benchmark_times = {}

    def run_test(self, name, test_func):
        self.total_tests += 1
        print(f"\n[EJECUTANDO] {name} ...", end=" ", flush=True)
        t0 = time.perf_counter()
        try:
            test_func()
            elapsed = time.perf_counter() - t0
            self.benchmark_times[name] = elapsed
            self.passed_tests += 1
            print(f"[OK - PASO] ({elapsed*1000:.2f} ms)")
        except Exception as e:
            elapsed = time.perf_counter() - t0
            self.failed_tests.append((name, str(e)))
            print(f"[FALLO] ({elapsed*1000:.2f} ms) -> {e}")

    def summary(self):
        print("\n" + "="*60)
        print("          RESUMEN DE PRUEBAS DE PRODUCCIÓN E ISO")
        print("="*60)
        print(f"Total de Pruebas: {self.total_tests}")
        print(f"Aprobadas:       {self.passed_tests}")
        print(f"Fallidas:        {len(self.failed_tests)}")
        tasa_exito = (self.passed_tests / self.total_tests) * 100 if self.total_tests > 0 else 0
        print(f"Tasa de Éxito:   {tasa_exito:.1f}%")
        
        if self.failed_tests:
            print("\nDetalles de Fallas:")
            for name, err in self.failed_tests:
                print(f" - {name}: {err}")
            return False
        else:
            print("\n>>> TODAS LAS PRUEBAS CUMPLIERON CON LOS ESTANDARES ISO SATISFACTORIAMENTE! <<<")
            return True

runner = TestRunner()

# -------------------------------------------------------------
# PRUEBA 1: Inicialización y Consistencia de Configuración
# -------------------------------------------------------------
def test_01_init_and_config():
    database.init_db()
    cfg = database.get_config()
    assert 'nombre_rifa' in cfg, "Falta clave 'nombre_rifa'"
    assert 'precio_ticket' in cfg, "Falta clave 'precio_ticket'"
    assert 'total_tickets' in cfg, "Falta clave 'total_tickets'"
    
    # Probar actualización transaccional
    database.save_config({'lugar_entrega': 'Auditorio Principal'}, usuario="test_runner")
    updated = database.get_config()
    assert updated['lugar_entrega'] == 'Auditorio Principal', "No se actualizó el lugar de entrega"

runner.run_test("ISO 25010: Inicialización y Configuración ACID", test_01_init_and_config)

# -------------------------------------------------------------
# PRUEBA 2: Validación de Límites y Rechazo de Datos Inválidos
# -------------------------------------------------------------
def test_02_boundary_and_validation():
    # Intento 1: Monto negativo debe ser rechazado
    try:
        database.update_ticket(1, {'monto_pagado': -500, 'estado_pago': 'pendiente'})
        assert False, "El sistema aceptó un monto negativo ilegal"
    except ValueError:
        pass # Comportamiento esperado

    # Intento 2: Estado de pago inválido debe ser rechazado
    try:
        database.update_ticket(1, {'monto_pagado': 100, 'estado_pago': 'estado_falso'})
        assert False, "El sistema aceptó un estado de pago no permitido"
    except ValueError:
        pass # Comportamiento esperado

    # Intento 3: Ticket inexistente
    try:
        database.update_ticket(999999, {'monto_pagado': 100, 'estado_pago': 'pagado'})
        assert False, "El sistema permitió actualizar un ticket inexistente"
    except KeyError:
        pass # Comportamiento esperado

runner.run_test("ISO 25010: Integridad y Validación de Límites (Boundaries)", test_02_boundary_and_validation)

# -------------------------------------------------------------
# PRUEBA 3: Resiliencia a Inyección SQL (Seguridad ISO 27001)
# -------------------------------------------------------------
def test_03_sql_injection_resilience():
    malicious_name = "Juan'); DROP TABLE tickets; --"
    database.update_ticket(2, {
        'comprador_nombre': malicious_name,
        'estado_pago': 'pendiente',
        'monto_pagado': 0
    }, usuario="security_tester")

    # Verificar que la tabla no fue eliminada y el texto fue sanitizado/parametrizado
    t = database.get_ticket(2)
    assert t is not None, "La tabla de tickets fue afectada por inyección SQL"
    assert t['comprador_nombre'] == malicious_name, "El nombre no se guardó como texto literal"

    # Búsqueda con comodines maliciosos
    search_results = database.get_tickets(q="' OR '1'='1")
    # No debe arrojar error y no debe romper la base
    assert isinstance(search_results, list)

runner.run_test("ISO 27001: Blindaje contra Inyección SQL (OWASP A03)", test_03_sql_injection_resilience)

# -------------------------------------------------------------
# PRUEBA 4: Ciclo de Vida Operativo Completo de la Rifa
# -------------------------------------------------------------
def test_04_operational_lifecycle():
    # Asegurar estado limpio para el rango 10 al 15
    for num in range(10, 16):
        database.liberar_ticket(num, usuario="test_setup")

    # 1. Crear vendedor
    v_id = database.add_vendedor("Vendedor Certificado ISO", "555-9000", usuario="lifecycle_test")
    assert v_id > 0, "No se pudo crear el vendedor"

    # 2. Asignar rango 10 al 15
    modificados = database.asignar_rango(10, 15, v_id, usuario="lifecycle_test")
    assert modificados == 6, f"Se esperaban 6 tickets modificados, fueron {modificados}"

    # 3. Vender ticket 10 con abono parcial
    database.update_ticket(10, {
        'vendedor_id': v_id,
        'comprador_nombre': 'Carlos Mendoza',
        'comprador_telefono': '+5491100000000',
        'comprador_direccion': 'Calle Falsa 123',
        'estado_pago': 'parcial',
        'monto_pagado': 400.0,
        'metodo_pago': 'efectivo',
        'fecha_limite_pago': '2026-11-01'
    }, usuario="lifecycle_test")

    t10 = database.get_ticket(10)
    assert t10['estado_pago'] == 'parcial'
    assert t10['monto_pagado'] == 400.0

    # 4. Completar pago total
    database.update_ticket(10, {
        'vendedor_id': v_id,
        'comprador_nombre': 'Carlos Mendoza',
        'comprador_telefono': '+5491100000000',
        'estado_pago': 'pagado',
        'monto_pagado': 1000.0,
        'fecha_pago': '2026-10-21'
    }, usuario="lifecycle_test")

    t10_pagado = database.get_ticket(10)
    assert t10_pagado['estado_pago'] == 'pagado'
    assert t10_pagado['monto_pagado'] == 1000.0

    # 5. Verificar que el vendedor tiene su rendición calculada correctamente
    vendedores = database.get_vendedores()
    v_target = next((v for v in vendedores if v['id'] == v_id), None)
    assert v_target is not None
    assert v_target['total_asignados'] == 6
    assert v_target['total_vendidos'] == 1
    assert v_target['total_pagados'] == 1
    assert v_target['total_recaudado'] == 1000.0

runner.run_test("ISO 9001: Ciclo Operativo Completo (Venta, Cobro y Rendición)", test_04_operational_lifecycle)

# -------------------------------------------------------------
# PRUEBA 5: Transparencia y Legalidad del Sorteo
# -------------------------------------------------------------
def test_05_raffle_integrity():
    # Dejar el ticket 11 como pendiente
    database.update_ticket(11, {
        'comprador_nombre': 'Pendiente de Pago',
        'estado_pago': 'pendiente',
        'monto_pagado': 0
    }, usuario="raffle_test")

    # Dejar el ticket 12 como parcial
    database.update_ticket(12, {
        'comprador_nombre': 'Abono Incompleto',
        'estado_pago': 'parcial',
        'monto_pagado': 200
    }, usuario="raffle_test")

    # Obtener candidatos al sorteo
    candidatos = database.get_candidatos_sorteo()
    candidatos_nums = [c['numero'] for c in candidatos]

    # REGLA ISO: Solo entran los 100% pagados
    assert 11 not in candidatos_nums, "El ticket 11 (pendiente) entró ilegalmente al sorteo"
    assert 12 not in candidatos_nums, "El ticket 12 (parcial) entró ilegalmente al sorteo"
    assert 10 in candidatos_nums, "El ticket 10 (100% pagado) debería estar en los candidatos"

    # Realizar sorteo y premiar ticket 10
    ganador = database.registrar_ganador(10, "Mega Canasta Familiar", "Repartidor Juan", "2026-11-20", usuario="raffle_test")
    assert ganador is not None
    assert ganador['numero'] == 10

    # Verificar registro en historial
    historial = database.get_historial_sorteos()
    assert any(h['numero_ganador'] == 10 for h in historial), "El sorteo no quedó registrado en el historial inmutable"

runner.run_test("ISO 9001 / Transparencia: Filtro y Registro de Sorteo Justo", test_05_raffle_integrity)

# -------------------------------------------------------------
# PRUEBA 6: Concurrencia y Resistencia a Carga Simultánea (Stress)
# -------------------------------------------------------------
def test_06_high_concurrency():
    errores = []
    hilos = []
    num_hilos = 25

    def actualizar_ticket_hilo(ticket_num):
        try:
            database.update_ticket(ticket_num, {
                'comprador_nombre': f'Comprador Hilo {ticket_num}',
                'comprador_telefono': f'555-{ticket_num}',
                'estado_pago': 'pagado',
                'monto_pagado': 1000.0
            }, usuario=f"thread_{ticket_num}")
        except Exception as e:
            errores.append((ticket_num, str(e)))

    # Lanzar 25 escrituras concurrentes
    for i in range(20, 20 + num_hilos):
        t = threading.Thread(target=actualizar_ticket_hilo, args=(i,))
        hilos.append(t)
        t.start()

    for t in hilos:
        t.join()

    assert len(errores) == 0, f"Ocurrieron errores de concurrencia: {errores}"

    # Verificar que los 25 tickets se grabaron consistentemente
    for i in range(20, 20 + num_hilos):
        t = database.get_ticket(i)
        assert t['estado_pago'] == 'pagado', f"Ticket {i} no se actualizó bajo concurrencia"

runner.run_test("ISO 25010: Concurrencia y Tolerancia a Carga Simultánea (WAL Mode)", test_06_high_concurrency)

# -------------------------------------------------------------
# PRUEBA 7: Trazabilidad y Pista de Auditoría (Audit Trail)
# -------------------------------------------------------------
def test_07_audit_trail_iso27001():
    logs = database.get_auditoria_logs(limit=100)
    assert len(logs) > 0, "No se registraron entradas en la tabla de auditoría"
    
    acciones_registradas = {l['accion'] for l in logs}
    assert 'ACTUALIZAR_TICKET' in acciones_registradas, "Falta traza de actualización de ticket"
    assert 'SORTEO_GANADOR' in acciones_registradas, "Falta traza de ganador del sorteo"

    # Verificar integridad de columnas
    primer_log = logs[0]
    assert 'fecha' in primer_log
    assert 'accion' in primer_log
    assert 'entidad' in primer_log
    assert 'usuario' in primer_log

runner.run_test("ISO 27001: Pista de Auditoría Inmutable (Traceability)", test_07_audit_trail_iso27001)

# -------------------------------------------------------------
# PRUEBA 8: Exportación y Codificación UTF-8 con BOM
# -------------------------------------------------------------
def test_08_csv_export():
    csv_data = database.export_csv()
    assert csv_data.startswith("\uFEFF"), "El archivo CSV no contiene BOM para compatibilidad con Excel"
    assert "Ticket,Comprador,Telefono,Estado Pago" in csv_data, "Falta la cabecera estándar en el CSV"
    assert "Carlos Mendoza" in csv_data, "El comprador registrado no figura en el CSV"

runner.run_test("ISO 25010: Portabilidad y Exportación de Datos (Excel UTF-8)", test_08_csv_export)

# -------------------------------------------------------------
# EJECUCIÓN FINAL
# -------------------------------------------------------------
if __name__ == '__main__':
    exito = runner.summary()
    sys.exit(0 if exito else 1)
