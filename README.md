# 🥫 Sistema de Gestión de Rifa de Alimentos (Python + SQLite)

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%20%7C%203.9%20%7C%203.10%20%7C%203.11%20%7C%203.12-blue?logo=python&logoColor=white" alt="Python Versions">
  <img src="https://img.shields.io/badge/Base%20de%20Datos-SQLite%20(WAL%20Mode)-003B57?logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/Licencia-MIT-green.svg" alt="License: MIT">
  <img src="https://img.shields.io/badge/Docker-Listo%20para%20Producci%C3%B3n-2496ED?logo=docker&logoColor=white" alt="Docker">
  <img src="https://img.shields.io/badge/Cumplimiento-ISO%2025010%20%7C%2027001%20%7C%209001-purple" alt="ISO Compliant">
</p>

---

## 📌 Descripción del Proyecto

El **Sistema de Gestión de Rifa de Alimentos** es una aplicación web integral, liviana y de alto rendimiento diseñada específicamente para coordinar la venta de tickets, el control financiero de pagos y morosos, la rendición de caja de vendedores, la logística de entrega de canastas de alimentos y la realización de sorteos transparentes en vivo.

Construida con la biblioteca estándar de **Python** (sin dependencias obligatorias de instalación) y persistencia en **SQLite transaccional**, está preparada para operar tanto localmente en un ordenador como desplegada en contenedores **Docker** o en redes locales (LAN) para acceso desde dispositivos móviles.

---

## 📚 Documentación del Proyecto

El repositorio cuenta con guías completas para cada perfil de usuario:

| Documento | Audiencia | Contenido |
| :--- | :--- | :--- |
| 📖 **[MANUAL_DE_USUARIO.md](./MANUAL_DE_USUARIO.md)** | **Organizadores (No Técnicos)** | Guía ilustrada: venta de tickets, registro de cobros, avisos directos por WhatsApp, asignación de talonarios y sorteo en vivo. |
| 🛠️ **[DOCUMENTACION_TECNICA.md](./DOCUMENTACION_TECNICA.md)** | **Desarrolladores y DevOps** | Arquitectura del software, modelo relacional SQLite, catálogo de endpoints REST y despliegue en red local. |
| 🏅 **[INFORME_PRUEBAS_ISO.md](./INFORME_PRUEBAS_ISO.md)** | **Auditores y Calidad** | Batería de pruebas automatizadas, pruebas de estrés con 25 hilos concurrentes y matriz de cumplimiento ISO/IEC 25010, 27001 y 9001. |
| 🤝 **[CONTRIBUTING.md](./CONTRIBUTING.md)** | **Colaboradores Open Source** | Guía para reportar errores, convención de commits y flujo de Pull Requests. |
| 🛡️ **[SECURITY.md](./SECURITY.md)** | **Seguridad** | Política de divulgación responsable de vulnerabilidades. |

---

## ⚡ Inicio Rápido

### Opción 1: En Windows (1 solo Clic)
Haz doble clic sobre el archivo:  
👉 **`iniciar_python.bat`**  
El navegador se abrirá automáticamente en: `http://localhost:8000`

### Opción 2: Desde la Terminal (Linux / macOS / Windows)
```bash
# En Linux o macOS:
chmod +x iniciar.sh
./iniciar.sh

# En Windows (PowerShell / CMD):
python server.py
# (O con el lanzador py):
py server.py
```

### Opción 3: Con Docker / Docker Compose
```bash
docker compose up -d
```
Accede desde tu navegador a: **[http://localhost:8000](http://localhost:8000)**

---

## 🌟 Funcionalidades Principales

1. **Gestión de Compradores y Ventas:**
   - Registro de datos del comprador, teléfono, dirección para entrega y notas.
   - Enlace directo a **WhatsApp** con mensajes automáticos de confirmación o cobro en 1 solo clic.
2. **Control Financiero y Plazos de Pago:**
   - Estados: `Disponible`, `Pendiente de Pago`, `Abono Parcial`, `Pagado (100%)`.
   - Control de saldos y **alertas visuales automáticas de pagos vencidos o próximos a vencer**.
3. **Control de Vendedores y Rendición de Caja:**
   - Asignación masiva de rangos de talones (ej: tickets del 1 al 50 a un promotor).
   - Balance contable de dinero cobrado en mano vs dinero pendiente de rendir.
4. **Logística de Entrega de Alimentos:**
   - Registro de responsable de entrega física ("quién entrega") y fecha programada.
   - Confirmación de entrega realizada con un clic.
5. **Sorteo Oficial Transparente:**
   - Extracción aleatoria que admite **únicamente tickets 100% pagados**.
   - Animación de ruleta de números con lluvia de confeti y registro histórico inmutable de ganadores.
6. **Recibos Digitales y Exportación:**
   - Emisión de comprobantes digitales imprimibles.
   - Exportación de la base de datos completa a Excel (CSV con codificación UTF-8 con BOM).

---

## 🧪 Ejecución de Pruebas Automatizadas

El proyecto incluye una suite completa de pruebas unitarias, de integración, concurrencia y seguridad:

```bash
python test_production_and_iso.py
```

---

## 📄 Licencia

Este proyecto se distribuye bajo la Licencia **MIT**. Consulta el archivo [LICENSE](./LICENSE) para más detalles.
