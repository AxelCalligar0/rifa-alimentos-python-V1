import os
import sys
import json
import urllib.parse
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from datetime import datetime
import database

PORT = int(os.environ.get('PORT', 8000))
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PUBLIC_DIR = os.path.join(BASE_DIR, 'public')

# Inicializar Base de Datos SQLite y Esquema de Auditoría
database.init_db()

class RifaHTTPRequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=PUBLIC_DIR, **kwargs)

    def _set_security_headers(self):
        """Cabeceras de Seguridad y Protección (Cumplimiento ISO/IEC 27001)"""
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('X-Frame-Options', 'SAMEORIGIN')
        self.send_header('X-XSS-Protection', '1; mode=block')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')

    def _send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self._set_security_headers()
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self):
        content_length = int(self.headers.get('Content-Length', 0))
        if content_length > 0:
            body = self.rfile.read(content_length).decode('utf-8')
            return json.loads(body)
        return {}

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)

        try:
            # 1. Health Check (Monitoreo de Producción ISO 25010)
            if path == '/api/health':
                dash = database.get_dashboard()
                return self._send_json({
                    'status': 'healthy',
                    'timestamp': datetime.now().isoformat(),
                    'engine': 'Python SQLite WAL',
                    'database': 'connected',
                    'tickets_total': dash['total'],
                    'vendidos': dash['vendidos']
                })

            elif path == '/api/config':
                return self._send_json(database.get_config())

            elif path == '/api/dashboard':
                return self._send_json(database.get_dashboard())

            elif path == '/api/auditoria':
                limit = int(query.get('limit', [50])[0])
                return self._send_json(database.get_auditoria_logs(limit))

            elif path == '/api/tickets':
                estado = query.get('estado', [None])[0]
                vendedor_id = query.get('vendedor_id', [None])[0]
                entrega = query.get('entrega', [None])[0]
                q = query.get('q', [None])[0]
                tickets = database.get_tickets(estado, vendedor_id, entrega, q)
                return self._send_json(tickets)

            elif path.startswith('/api/tickets/'):
                num_str = path.split('/')[-1]
                if num_str.isdigit():
                    ticket = database.get_ticket(int(num_str))
                    if ticket:
                        return self._send_json(ticket)
                    return self._send_json({'error': 'Ticket no encontrado'}, status=404)

            elif path == '/api/vendedores':
                return self._send_json(database.get_vendedores())

            elif path == '/api/sorteo/candidatos':
                return self._send_json(database.get_candidatos_sorteo())

            elif path == '/api/sorteo/historial':
                return self._send_json(database.get_historial_sorteos())

            elif path == '/api/export/csv':
                csv_content = database.export_csv().encode('utf-8')
                self.send_response(200)
                self.send_header('Content-Type', 'text/csv; charset=utf-8')
                self.send_header('Content-Disposition', 'attachment; filename="control_rifa_alimentos.csv"')
                self.send_header('Content-Length', str(len(csv_content)))
                self._set_security_headers()
                self.end_headers()
                self.wfile.write(csv_content)
                return

            # Servir estáticos
            return super().do_GET()

        except Exception as e:
            return self._send_json({'error': str(e)}, status=500)

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        try:
            body = self._read_json_body()

            if path == '/api/config':
                database.save_config(body)
                return self._send_json({'success': True, 'message': 'Configuración guardada'})

            elif path == '/api/tickets/asignar-rango':
                desde = body.get('desde')
                hasta = body.get('hasta')
                vendedor_id = body.get('vendedor_id')
                modificados = database.asignar_rango(desde, hasta, vendedor_id)
                return self._send_json({'success': True, 'modificados': modificados})

            elif path.startswith('/api/tickets/') and path.endswith('/liberar'):
                parts = path.split('/')
                numero = int(parts[3])
                database.liberar_ticket(numero)
                return self._send_json({'success': True, 'message': f'Ticket #{numero} liberado'})

            elif path == '/api/vendedores':
                nombre = body.get('nombre')
                telefono = body.get('telefono')
                new_id = database.add_vendedor(nombre, telefono)
                return self._send_json({'success': True, 'id': new_id})

            elif path == '/api/sorteo/realizar':
                numero = int(body.get('numero'))
                premio = body.get('premio')
                responsable = body.get('responsable_entrega')
                fecha_programada = body.get('fecha_entrega_programada')
                ganador = database.registrar_ganador(numero, premio, responsable, fecha_programada)
                return self._send_json({'success': True, 'ganador': ganador})

            self._send_json({'error': 'Ruta POST no encontrada'}, status=404)

        except ValueError as ve:
            return self._send_json({'error': str(ve)}, status=400)
        except Exception as e:
            return self._send_json({'error': str(e)}, status=500)

    def do_PUT(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        try:
            body = self._read_json_body()
            if path.startswith('/api/tickets/'):
                num_str = path.split('/')[-1]
                if num_str.isdigit():
                    database.update_ticket(int(num_str), body)
                    return self._send_json({'success': True, 'message': f'Ticket #{num_str} actualizado'})

            self._send_json({'error': 'Ruta PUT no encontrada'}, status=404)

        except ValueError as ve:
            return self._send_json({'error': str(ve)}, status=400)
        except KeyError as ke:
            return self._send_json({'error': str(ke)}, status=404)
        except Exception as e:
            return self._send_json({'error': str(e)}, status=500)

    def do_DELETE(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        try:
            if path.startswith('/api/vendedores/'):
                v_id_str = path.split('/')[-1]
                if v_id_str.isdigit():
                    database.delete_vendedor(int(v_id_str))
                    return self._send_json({'success': True, 'message': 'Vendedor eliminado'})

            self._send_json({'error': 'Ruta DELETE no encontrada'}, status=404)

        except Exception as e:
            return self._send_json({'error': str(e)}, status=500)

def run():
    server_address = ('', PORT)
    httpd = ThreadingHTTPServer(server_address, RifaHTTPRequestHandler)
    print("=======================================================")
    print("  SISTEMA DE GESTION DE RIFA DE ALIMENTOS (PRODUCCION)")
    print(f"  Servidor activo en: http://localhost:{PORT}")
    print("  Seguridad: ISO 27001 Headers & Trazabilidad Activas")
    print("=======================================================")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
        httpd.server_close()

if __name__ == '__main__':
    run()
