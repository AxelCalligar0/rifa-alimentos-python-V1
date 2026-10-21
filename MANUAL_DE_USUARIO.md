# 📖 Manual de Uso del Sistema de Rifa de Alimentos
### *Guía práctica paso a paso para organizadores, administradores y colaboradores*

---

¡Bienvenido al **Sistema de Gestión de Rifa de Alimentos**! Este manual ha sido redactado de forma sencilla, clara y sin tecnicismos para que cualquier persona del equipo pueda gestionar la rifa con total confianza y sin perder ningún detalle.

---

## 📑 Índice de Contenidos

1. [¿Para qué sirve este sistema?](#1-para-qué-sirve-este-sistema)
2. [Cómo abrir el programa en 1 solo paso](#2-cómo-abrir-el-programa-en-1-solo-paso)
3. [Entendiendo la Pantalla Principal (El Tablero de Control)](#3-entendiendo-la-pantalla-principal)
4. [¿Qué significan los colores de los tickets?](#4-qué-significan-los-colores-de-los-tickets)
5. [Paso a Paso: Cómo vender o reservar un ticket](#5-paso-a-paso-cómo-vender-o-reservar-un-ticket)
6. [Paso a Paso: Cómo registrar un pago o abono parcial](#6-paso-a-paso-cómo-registrar-un-pago-o-abono-parcial)
7. [Paso a Paso: Cómo recordar pagos por WhatsApp con un clic](#7-paso-a-paso-cómo-recordar-pagos-por-whatsapp)
8. [Paso a Paso: Cómo repartir talonarios a los vendedores (Asignar Rangos)](#8-paso-a-paso-cómo-repartir-talonarios-a-los-vendedores)
9. [Paso a Paso: Control de caja y rendición de dinero por vendedor](#9-paso-a-paso-control-de-caja-y-rendición-de-dinero)
10. [Paso a Paso: Logística de entrega de las canastas de alimentos](#10-paso-a-paso-logística-de-entrega-de-los-alimentos)
11. [¡El Gran Momento!: Cómo realizar el Sorteo Transparente](#11-el-gran-momento-cómo-realizar-el-sorteo-transparente)
12. [Cómo emitir un recibo o descargar la lista a Excel](#12-cómo-emitir-un-recibo-o-descargar-a-excel)
13. [Preguntas Frecuentes y Solución de Dudas](#13-preguntas-frecuentes)

---

## 1. ¿Para qué sirve este sistema?

Organizar una rifa de alimentos (canastas familiares, despensas o combos de víveres) suele ser complicado si se hace en papel o cuadernos: los números se pierden, no se sabe quién ya pagó, quién tiene la plata en mano, o quién debe llevar la comida al ganador.

Este sistema soluciona todo eso de forma automática:
- Sabe **cuántos tickets quedan disponibles** y cuántos ya se vendieron.
- Registra **quién compró**, su número de teléfono y su dirección.
- Te avisa **quién falta por pagar** y cuándo vence su plazo.
- Controla **cuánto dinero tiene cada vendedor en su bolsillo** y cuánto debe entregar a la caja general.
- Registra **quién es el responsable de entregar el alimento** y la fecha programada.
- Realiza el **sorteo en vivo** con ruleta y confeti, asegurando que **solo participen quienes pagaron al 100%**.

---

## 2. Cómo abrir el programa en 1 solo paso

No necesitas instalar programas complicados ni escribir comandos raros:

1. Ve a la carpeta del programa:  
   `C:\Users\WooMi\.gemini\antigravity\scratch\rifa-alimentos-python`
2. Haz **doble clic** sobre el archivo llamado:  
   👉 **`iniciar_python.bat`**
3. ¡Listo! Se abrirá una pequeña ventana negra que prepara todo y, de inmediato, tu navegador de internet (Chrome, Edge, etc.) abrirá la pantalla del sistema en la dirección:  
   `http://localhost:8000`

> [!NOTE]  
> Mantén la pequeña ventana negra minimizada mientras uses el sistema. Cuando termines de trabajar, simplemente ciérrala.

---

## 3. Entendiendo la Pantalla Principal

Al entrar, verás 6 tarjetas con números grandes que te dan el estado de la rifa en tiempo real:

1. **Total:** La cantidad total de tickets emitidos (ej: 100).
2. **Disponibles (Verde claro):** Los tickets libres que aún no tienen dueño.
3. **Vendidos (Azul):** La cantidad de tickets que ya están apartados o comprados.
4. **Pagados (Verde esmeralda):** Tickets que ya están 100% cobrados y listos para participar en el sorteo.
5. **Por Cobrar (Amarillo):** Dinero que la gente todavía debe de sus números.
6. **Recaudado (Verde oscuro):** Dinero real que ya ingresó a la caja.

Justo debajo verás la **Barra de Progreso**, que te muestra qué porcentaje de la meta económica ya se ha conseguido.

---

## 4. ¿Qué significan los colores de los tickets?

En la pestaña **"Gestión de Tickets"**, verás los números organizados en casilleros. Cada color te indica su situación:

| Color del Ticket | Significado | ¿Qué acción tomar? |
| :--- | :--- | :--- |
| ⚪ **Blanco / Gris** | **Disponible** | Está libre para ofrecer y vender a un nuevo comprador. |
| 🟢 **Verde** | **Pagado 100%** | Ya fue pagado en su totalidad. Habilitado para ganar la rifa. |
| 🟡 **Amarillo** | **Pendiente** | Está reservado a nombre de alguien, pero aún no lo ha pagado. |
| 🔵 **Azul** | **Abono Parcial** | El comprador pagó una parte y debe el resto. |
| 🟣 **Morado con Copa** | **Ganador** | Es el ticket premiado que sacó la canasta de alimentos. |

---

## 5. Paso a Paso: Cómo vender o reservar un ticket

1. Ve a la pestaña **"Gestión de Tickets"**.
2. Haz clic sobre el **número de ticket** que deseas vender (por ejemplo, el `#015`).
3. Se abrirá una ventana emergente:
   - **Estado de Pago:** Cámbialo a `Pendiente` (si te lo apartaron) o a `Pagado Completo` (si ya te entregaron el dinero).
   - **Vendedor / Responsable:** Selecciona quién realizó la venta.
   - **Nombre Completo:** Escribe el nombre del comprador (ej: *María Gómez*).
   - **Teléfono / WhatsApp:** Escribe su número (ej: *+54 9 11 2345-6789*).
   - **Dirección / Punto de Entrega:** Dirección donde se entregará el combo de comida si resulta ganador.
   - **Fecha Límite de Pago:** Si te lo apartó, define hasta qué fecha tiene tiempo para pagar antes de que liberes el número.
4. Haz clic en el botón verde **"Guardar Ticket"**.

---

## 6. Paso a Paso: Cómo registrar un pago o abono parcial

Si un comprador te apartó un número y hoy viene a pagar:

1. Busca el ticket por su número o por el nombre del comprador en la barra de búsqueda.
2. Haz clic sobre el ticket.
3. Si paga el **total**:
   - Cambia el Estado de Pago a `Pagado Completo (100%)`.
   - El sistema pondrá automáticamente el valor total en el monto pagado.
4. Si hace un **pago parcial** (por ejemplo, el ticket vale $1.000 y te entrega $500):
   - Cambia el Estado a `Abono Parcial`.
   - En **Monto Pagado ($)** escribe `500`.
   - Selecciona el **Método de Pago** (Efectivo, Transferencia bancaria, etc.).
5. Presiona **"Guardar Ticket"**. El sistema actualizará al instante cuánto dinero le falta abonar.

---

## 7. Paso a Paso: Cómo recordar pagos por WhatsApp

El sistema tiene un botón inteligente para comunicarte con los compradores sin tener que agendar el contacto manualmente:

1. Abre el ticket de la persona que debe dinero.
2. Al lado del campo de teléfono, haz clic en el botón verde con el icono de **WhatsApp** 💬.
3. Se abrirá WhatsApp Web o la aplicación en tu celular con un mensaje ya redactado:
   > *"Hola María, te contacto respecto a tu número #015 de la Gran Rifa de Canasta de Alimentos (Precio: $1.000). Te recordamos que la fecha límite de pago es pronto. ¿Pudiste realizar la transferencia o prefieres abonar en efectivo? ¡Muchas gracias!"*
4. Solo presionas "Enviar" y listo.

---

## 8. Paso a Paso: Cómo repartir talonarios a los vendedores

Si tienes colaboradores (por ejemplo, Carlos y Ana) y quieres darle a Carlos los números del 1 al 30:

1. En la parte superior de la pantalla, haz clic en el botón **"Asignar Rango"**.
2. Completa los 3 campos:
   - **Desde el Ticket #:** `1`
   - **Hasta el Ticket #:** `30`
   - **Vendedor a Cargo:** Selecciona a `Carlos Rodríguez`.
3. Haz clic en **"Asignar Tickets"**.
4. ¡Listo! Esos 30 tickets quedan formalmente asignados bajo la responsabilidad de Carlos.

---

## 9. Paso a Paso: Control de caja y rendición de dinero

Para evitar confusiones con el dinero recaudado:

1. Ve a la pestaña **"Vendedores y Cuentas"**.
2. Verás una tarjeta por cada vendedor registrado que te muestra:
   - Cuántos tickets se le asignaron.
   - Cuántos ha vendido y cuántos ya están pagados.
   - **Total Cobrado (En Mano):** La cantidad exacta de dinero que el vendedor ya cobró de la gente y que debe rendir a la administración.
   - **Pendiente por Cobrar:** El dinero de tickets que apartó pero que sus clientes aún no le han pagado.
3. Puedes hacer clic en **"Ver sus tickets"** para ver únicamente la lista de números que tiene esa persona a su cargo.

---

## 10. Paso a Paso: Logística de entrega de los alimentos

Cuando se rifan alimentos (carnes, lácteos, verduras, canastas navideñas o víveres secos), la puntualidad de la entrega es clave para que no se arruinen los productos perecederos:

1. Ve a la pestaña **"Entrega de Alimentos"**.
2. Allí verás la lista de tickets vendidos con su dirección pactada.
3. Podrás asignar:
   - **Quién Entrega:** Nombre del chofer o voluntario que llevará la canasta (ej: *Carlos Rodríguez*).
   - **Fecha Programada:** Día y hora en que se llevará el paquete.
4. Cuando el alimento haya sido entregado al beneficiario, haz clic en el botón verde **"Marcar Entregado"**.
5. El sistema cambiará el estado a `Entregado` con doble tilde verde.

---

## 11. ¡El Gran Momento!: Cómo realizar el Sorteo Transparente

Llegó el día del sorteo y quieres que sea 100% legal, justo y transparente:

1. Ve a la pestaña **"Sorteo Transparente"**.
2. Verás un cartel que indica cuántos tickets están habilitados.
   > **Regla de oro del sistema:** Solo pueden participar los números que estén **vendidos y 100% pagados**. Los números libres o con deuda quedan automáticamente excluidos.
3. En el campo **"Premio a Sortear"**, confirma el premio (ej: *1er Premio: Mega Canasta Familiar de Alimentos*).
4. Si estás proyectando la pantalla o transmitiendo en vivo por Facebook/Instagram, haz clic en el gran botón dorado:  
   👉 **¡Girar y Extraer Ganador!**
5. La pantalla comenzará a rodar números a toda velocidad durante más de 3 segundos, creando suspenso, y se detendrá exactamente en el ticket ganador, lanzando una **lluvia de confeti** 🎉.
6. El sistema mostrará el nombre del comprador, su teléfono y quién le vendió el ticket. Además, el resultado quedará guardado para siempre en el **Historial de Ganadores**.

---

## 12. Cómo emitir un recibo o descargar a Excel

### Recibo o Comprobante Digital:
1. Abre el ticket del comprador.
2. Haz clic en el botón **"Recibo Digital"**.
3. Se abrirá una ventana con el diseño oficial del comprobante: muestra el número de ticket, datos del comprador, fecha del sorteo, monto pagado y código de barras.
4. Puedes presionar **"Imprimir"** para guardarlo en papel o como PDF, o tomarle una captura de pantalla para mandárselo al cliente.

### Exportar a Excel:
1. En la barra superior verde, haz clic en **"Exportar Excel"**.
2. Se descargará de inmediato un archivo `.csv` que abre directamente en Microsoft Excel con la lista completa, los compradores, teléfonos, pagos y entregas ordenados en columnas.

---

## 13. Preguntas Frecuentes

#### ¿Qué pasa si un comprador se arrepiente y ya no quiere el número?
Abre el ticket y haz clic en el botón rojo **"Liberar Ticket"**. El sistema borrará el nombre del comprador, pondrá el saldo en $0 y el número volverá a quedar de color blanco (Disponible) para que se lo vendas a otra persona.

#### ¿Puedo cambiar el precio del ticket o agregar más números?
Sí. Ve a la pestaña **"Configuración"**, cambia el precio o aumenta el total de tickets (por ejemplo de 100 a 200) y presiona **"Guardar Configuración"**. El sistema creará automáticamente los números nuevos sin borrar lo que ya tenías anotado.

#### ¿Dónde se guardan mis datos? ¿Se borran si apago la computadora?
No se borran nunca. Toda la información se guarda de forma segura en el archivo `rifa.db` dentro de la carpeta del programa. Puedes apagar y encender tu equipo cuantas veces quieras y tus datos seguirán intactos.
