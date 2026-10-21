# 🥫 Sistema de Gestión de Rifa de Alimentos (Python + SQLite)

Sistema integral desarrollado en **Python 3** y **SQLite** para la organización, control financiero, gestión de vendedores y logística de entrega de rifas de canastas de alimentos, víveres y despensas.

---

## 📚 Documentación Disponible

Este repositorio cuenta con manuales completos adaptados a cada tipo de usuario:

| Documento | ¿Para quién es? | Contenido Principal |
| :--- | :--- | :--- |
| 📖 **[MANUAL_DE_USUARIO.md](file:///C:/Users/WooMi/.gemini/antigravity/scratch/rifa-alimentos-python/MANUAL_DE_USUARIO.md)** | **Organizadores y Colaboradores (No técnicos)** | Guía paso a paso ilustrada: cómo vender tickets, registrar pagos, mandar avisos por WhatsApp, repartir talonarios y realizar el sorteo en vivo. |
| 🛠️ **[DOCUMENTACION_TECNICA.md](file:///C:/Users/WooMi/.gemini/antigravity/scratch/rifa-alimentos-python/DOCUMENTACION_TECNICA.md)** | **Desarrolladores y Administradores de Sistemas** | Arquitectura del sistema, diagrama entidad-relación de la base de datos, especificación completa de la API REST, concurrencia y despliegue en red local. |

---

## ⚡ Inicio Rápido en 1 Clic

### En Windows (Doble Clic):
Haz doble clic sobre el archivo:
👉 **[`iniciar_python.bat`](file:///C:/Users/WooMi/.gemini/antigravity/scratch/rifa-alimentos-python/iniciar_python.bat)**

El sistema se iniciará automáticamente y abrirá tu navegador en:  
🌐 **`http://localhost:8000`**

### Desde la Terminal (PowerShell / CMD):
```powershell
cd C:\Users\WooMi\.gemini\antigravity\scratch\rifa-alimentos-python
python server.py
# (O si usas el lanzador py: py server.py)
```

---

## 🌟 Funcionalidades Destacadas

- **Control de Compradores:** Registro ágil de compradores, teléfonos y direcciones para entrega domiciliaria.
- **Botón Inteligente de WhatsApp:** Generación de recordatorios de cobro y agradecimiento con mensaje personalizado en 1 solo clic.
- **Control Financiero:** Visualización de cobros pendientes, pagos parciales y alertas de fecha límite de pago.
- **Rendición de Cuentas por Vendedor:** Asignación masiva por rangos y balance de dinero recaudado en mano vs dinero por rendir.
- **Logística de Entrega:** Registro de quién entrega los alimentos, fecha pactada y confirmación de entrega realizada.
- **Sorteo Transparente:** Selección aleatoria en vivo con ruleta y confeti, restringida **exclusivamente a tickets 100% pagados**.
- **Comprobantes y Exportación:** Recibo imprimible con código de verificación y descarga directa a Excel (.csv).

---

## 🗄️ Base de Datos
El sistema utiliza una base de datos local SQLite almacenada en [`rifa.db`](file:///C:/Users/WooMi/.gemini/antigravity/scratch/rifa-alimentos-python/rifa.db), garantizando persistencia permanente, velocidad instantánea y respaldos sencillos con solo copiar el archivo.
