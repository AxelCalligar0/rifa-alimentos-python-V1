// Estado Global de la Aplicación
let currentConfig = {};
let currentTickets = [];
let currentVendedores = [];
let modoVista = 'grid'; // 'grid' | 'tabla'
let ticketSeleccionado = null;
let sorteoAnimando = false;

// Inicialización
document.addEventListener('DOMContentLoaded', async () => {
  if (window.lucide) {
    lucide.createIcons();
  }
  await cargarConfiguracion();
  await cargarVendedores();
  await cargarDashboard();
  await cargarTickets();
  await cargarHistorialSorteo();
  setupEventListeners();
});

function setupEventListeners() {
  document.getElementById('filtroBuscar')?.addEventListener('input', debounce(aplicarFiltrosTickets, 250));
  document.getElementById('filtroEstadoPago')?.addEventListener('change', aplicarFiltrosTickets);
  document.getElementById('filtroVendedor')?.addEventListener('change', aplicarFiltrosTickets);
  document.getElementById('filtroEntrega')?.addEventListener('change', aplicarFiltrosTickets);
}

function debounce(func, wait) {
  let timeout;
  return function(...args) {
    clearTimeout(timeout);
    timeout = setTimeout(() => func.apply(this, args), wait);
  };
}

// Navegación de Pestañas
function cambiarPestana(pId) {
  const secciones = ['dashboard', 'tickets', 'vendedores', 'entregas', 'sorteo', 'ajustes'];
  for (const s of secciones) {
    const secEl = document.getElementById(`sec-${s}`);
    const tabEl = document.getElementById(`tab-${s}`);
    if (secEl && tabEl) {
      if (s === pId) {
        secEl.classList.remove('hidden');
        tabEl.classList.add('active-tab', 'text-white', 'bg-white/20');
        tabEl.classList.remove('text-emerald-200');
      } else {
        secEl.classList.add('hidden');
        tabEl.classList.remove('active-tab', 'text-white', 'bg-white/20');
        tabEl.classList.add('text-emerald-200');
      }
    }
  }

  // Refrescar datos según la pestaña activa
  if (pId === 'dashboard') cargarDashboard();
  if (pId === 'tickets') cargarTickets();
  if (pId === 'vendedores') cargarVendedores();
  if (pId === 'entregas') cargarEntregas();
  if (pId === 'sorteo') prepararSorteo();
}

// ==========================================
// CONFIGURACIÓN
// ==========================================
async function cargarConfiguracion() {
  try {
    const res = await fetch('/api/config');
    currentConfig = await res.json();

    document.getElementById('headerTituloRifa').innerText = currentConfig.nombre_rifa || 'Rifa de Alimentos';
    document.getElementById('headerFechaSorteo').innerText = formatearFecha(currentConfig.fecha_sorteo) || '--/--/----';
    document.getElementById('headerPrecioTicket').innerText = formatearMoneda(currentConfig.precio_ticket);
    document.getElementById('dashboardDescPremio').innerText = currentConfig.descripcion_premios || 'Sin descripción';

    // Rellenar formulario de ajustes
    document.getElementById('conf_nombre_rifa').value = currentConfig.nombre_rifa || '';
    document.getElementById('conf_precio_ticket').value = currentConfig.precio_ticket || '1000';
    document.getElementById('conf_total_tickets').value = currentConfig.total_tickets || '100';
    document.getElementById('conf_fecha_sorteo').value = currentConfig.fecha_sorteo || '';
    document.getElementById('conf_lugar_entrega').value = currentConfig.lugar_entrega || '';
    document.getElementById('conf_descripcion_premios').value = currentConfig.descripcion_premios || '';
  } catch (error) {
    console.error('Error al cargar configuración:', error);
  }
}

async function guardarConfiguracion(e) {
  e.preventDefault();
  const datos = {
    nombre_rifa: document.getElementById('conf_nombre_rifa').value,
    precio_ticket: document.getElementById('conf_precio_ticket').value,
    total_tickets: document.getElementById('conf_total_tickets').value,
    fecha_sorteo: document.getElementById('conf_fecha_sorteo').value,
    lugar_entrega: document.getElementById('conf_lugar_entrega').value,
    descripcion_premios: document.getElementById('conf_descripcion_premios').value,
  };

  try {
    const res = await fetch('/api/config', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(datos)
    });
    const result = await res.json();
    if (result.success) {
      alert('Configuración guardada exitosamente');
      await cargarConfiguracion();
      await cargarDashboard();
      await cargarTickets();
      if (window.lucide) lucide.createIcons();
    }
  } catch (error) {
    alert('Error al guardar configuración: ' + error.message);
  }
}

// ==========================================
// DASHBOARD
// ==========================================
async function cargarDashboard() {
  try {
    const res = await fetch('/api/dashboard');
    const data = await res.json();

    document.getElementById('cardTotalTickets').innerText = data.total;
    document.getElementById('cardDisponibles').innerText = data.disponibles;
    const porcLibres = data.total > 0 ? Math.round((data.disponibles / data.total) * 100) : 0;
    document.getElementById('cardPorcDisponibles').innerText = `${porcLibres}% libres`;

    document.getElementById('cardVendidos').innerText = data.vendidos;
    const porcVendidos = data.total > 0 ? Math.round((data.vendidos / data.total) * 100) : 0;
    document.getElementById('cardPorcVendidos').innerText = `${porcVendidos}% del total`;

    document.getElementById('cardPagados').innerText = data.pagados;
    document.getElementById('cardPendientes').innerText = data.pendientes + data.parciales;
    document.getElementById('cardMontoPorCobrar').innerText = `${formatearMoneda(data.porCobrar)} pendientes`;

    document.getElementById('cardRecaudado').innerText = formatearMoneda(data.recaudado);
    document.getElementById('cardMetaTotal').innerText = `Meta: ${formatearMoneda(data.metaEsperada)}`;

    // Progreso
    const porcPagadoMeta = data.metaEsperada > 0 ? (data.recaudado / data.metaEsperada) * 100 : 0;
    const porcPendienteMeta = data.metaEsperada > 0 ? (data.porCobrar / data.metaEsperada) * 100 : 0;

    document.getElementById('progresoPagado').style.width = `${Math.min(porcPagadoMeta, 100)}%`;
    document.getElementById('progresoPendiente').style.width = `${Math.min(porcPendienteMeta, 100 - porcPagadoMeta)}%`;
    document.getElementById('labelPorcentajeMeta').innerText = `${Math.round(porcPagadoMeta)}% de meta recaudada`;
    document.getElementById('resumenMetaNumeros').innerText = `${formatearMoneda(data.recaudado)} / ${formatearMoneda(data.metaEsperada)}`;

    // Entregas
    document.getElementById('statEntregadosCount').innerText = data.entregados;
    document.getElementById('statPorEntregarCount').innerText = data.pendientesEntrega;
    document.getElementById('badgeEntregasPendientes').innerText = `${data.pendientesEntrega} pendientes`;

    // Morosos / Pagos pendientes próximos
    renderizarMorosos(data.morosos);

    if (window.lucide) lucide.createIcons();
  } catch (error) {
    console.error('Error al cargar dashboard:', error);
  }
}

function renderizarMorosos(morosos) {
  const container = document.getElementById('listaMorosos');
  const badge = document.getElementById('badgeCantMorosos');
  badge.innerText = morosos.length;

  if (!morosos || morosos.length === 0) {
    container.innerHTML = '<p class="text-slate-400 py-3 text-center">No hay cobros vencidos o urgentes pendientes.</p>';
    return;
  }

  container.innerHTML = morosos.map(m => `
    <div class="py-2.5 flex items-center justify-between gap-2 hover:bg-slate-50 px-1 rounded transition">
      <div class="flex items-center gap-2">
        <span class="font-bold font-heading text-amber-800 bg-amber-100 px-2 py-0.5 rounded text-xs">#${padNumero(m.numero)}</span>
        <div>
          <strong class="text-slate-800">${escapeHtml(m.comprador_nombre || 'Sin nombre')}</strong>
          <div class="text-[10px] text-slate-500">
            Vendedor: <span class="text-slate-700 font-medium">${escapeHtml(m.vendedor_nombre || 'Sin asignar')}</span>
          </div>
        </div>
      </div>
      <div class="text-right">
        <span class="text-[11px] font-bold text-red-600 block">Límite: ${formatearFecha(m.fecha_limite_pago)}</span>
        <button onclick="abrirModalTicket(${m.numero})" class="text-[10px] text-emerald-700 hover:underline font-semibold">
          Cobrar / Editar
        </button>
      </div>
    </div>
  `).join('');
}

function filtrarSoloPendientes() {
  cambiarPestana('tickets');
  document.getElementById('filtroEstadoPago').value = 'pendiente';
  aplicarFiltrosTickets();
}

// ==========================================
// VENDEDORES
// ==========================================
async function cargarVendedores() {
  try {
    const res = await fetch('/api/vendedores');
    currentVendedores = await res.json();

    // Actualizar selects de vendedores
    actualizarSelectsVendedores();

    // Renderizar tarjetas en la sección de Vendedores
    renderizarVendedoresGrid(currentVendedores);

    if (window.lucide) lucide.createIcons();
  } catch (error) {
    console.error('Error al cargar vendedores:', error);
  }
}

function actualizarSelectsVendedores() {
  const selectFiltro = document.getElementById('filtroVendedor');
  const selectTicket = document.getElementById('ticketVendedorId');
  const selectRango = document.getElementById('rangoVendedorId');

  const optionsFiltro = '<option value="todos">Todos los vendedores</option><option value="sin_asignar">Sin Asignar</option>' +
    currentVendedores.map(v => `<option value="${v.id}">${escapeHtml(v.nombre)}</option>`).join('');

  const optionsForm = '<option value="">Sin Asignar</option>' +
    currentVendedores.map(v => `<option value="${v.id}">${escapeHtml(v.nombre)}</option>`).join('');

  if (selectFiltro) selectFiltro.innerHTML = optionsFiltro;
  if (selectTicket) selectTicket.innerHTML = optionsForm;
  if (selectRango) selectRango.innerHTML = optionsForm;
}

function renderizarVendedoresGrid(vendedores) {
  const container = document.getElementById('gridVendedores');
  if (!vendedores || vendedores.length === 0) {
    container.innerHTML = '<p class="text-slate-400 col-span-full text-center py-6">No hay vendedores registrados.</p>';
    return;
  }

  container.innerHTML = vendedores.map(v => {
    const porcVendido = v.total_asignados > 0 ? Math.round((v.total_vendidos / v.total_asignados) * 100) : 0;
    return `
      <div class="bg-white p-5 rounded-xl border border-slate-200 shadow-sm flex flex-col justify-between">
        <div>
          <div class="flex items-start justify-between mb-3">
            <div>
              <h3 class="font-bold text-slate-800 text-sm flex items-center gap-1.5">
                <i data-lucide="user" class="w-4 h-4 text-emerald-600"></i>
                <span>${escapeHtml(v.nombre)}</span>
              </h3>
              <p class="text-[11px] text-slate-400">${escapeHtml(v.telefono || 'Sin teléfono')}</p>
            </div>
            <span class="text-[10px] font-bold px-2 py-0.5 rounded-full ${v.total_pendientes > 0 ? 'bg-amber-100 text-amber-800' : 'bg-emerald-100 text-emerald-800'}">
              ${v.total_pendientes > 0 ? `${v.total_pendientes} por cobrar` : 'Al día'}
            </span>
          </div>

          <div class="grid grid-cols-3 gap-2 text-center bg-slate-50 p-2.5 rounded-lg border border-slate-100 mb-3 text-xs">
            <div>
              <span class="text-slate-400 block text-[10px] uppercase">Asignados</span>
              <strong class="text-slate-700">${v.total_asignados}</strong>
            </div>
            <div>
              <span class="text-slate-400 block text-[10px] uppercase">Vendidos</span>
              <strong class="text-indigo-600">${v.total_vendidos}</strong>
            </div>
            <div>
              <span class="text-slate-400 block text-[10px] uppercase">Pagados</span>
              <strong class="text-emerald-600">${v.total_pagados}</strong>
            </div>
          </div>

          <!-- Barra de avance de ventas -->
          <div class="mb-3">
            <div class="flex justify-between text-[11px] text-slate-500 mb-1">
              <span>Efectividad de Venta</span>
              <span class="font-bold">${porcVendido}%</span>
            </div>
            <div class="w-full bg-slate-100 rounded-full h-2 overflow-hidden">
              <div class="bg-emerald-500 h-full" style="width: ${porcVendido}%"></div>
            </div>
          </div>

          <!-- Finanzas y Rendición de Caja -->
          <div class="bg-emerald-50/60 p-3 rounded-lg border border-emerald-100 text-xs space-y-1">
            <div class="flex justify-between">
              <span class="text-emerald-900 font-medium">Total Cobrado (En Mano):</span>
              <strong class="text-emerald-800">${formatearMoneda(v.total_recaudado)}</strong>
            </div>
            <div class="flex justify-between">
              <span class="text-amber-900 font-medium">Pendiente por Cobrar:</span>
              <strong class="text-amber-800">${formatearMoneda(v.total_por_cobrar)}</strong>
            </div>
          </div>
        </div>

        <div class="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-xs">
          <button onclick="verTicketsDeVendedor(${v.id})" class="text-emerald-700 hover:text-emerald-800 font-bold flex items-center gap-1">
            <i data-lucide="eye" class="w-3.5 h-3.5"></i>
            <span>Ver sus tickets</span>
          </button>
          <button onclick="eliminarVendedor(${v.id}, '${escapeHtml(v.nombre)}')" class="text-slate-400 hover:text-red-600 p-1 rounded" title="Eliminar vendedor">
            <i data-lucide="trash-2" class="w-3.5 h-3.5"></i>
          </button>
        </div>
      </div>
    `;
  }).join('');
}

function verTicketsDeVendedor(vendedorId) {
  cambiarPestana('tickets');
  document.getElementById('filtroVendedor').value = vendedorId;
  document.getElementById('filtroEstadoPago').value = 'todos';
  document.getElementById('filtroBuscar').value = '';
  aplicarFiltrosTickets();
}

function abrirModalNuevoVendedor() {
  document.getElementById('nuevoVendedorNombre').value = '';
  document.getElementById('nuevoVendedorTelefono').value = '';
  document.getElementById('modalNuevoVendedor').classList.remove('hidden');
}

function cerrarModalNuevoVendedor() {
  document.getElementById('modalNuevoVendedor').classList.add('hidden');
}

async function guardarNuevoVendedor(e) {
  e.preventDefault();
  const nombre = document.getElementById('nuevoVendedorNombre').value;
  const telefono = document.getElementById('nuevoVendedorTelefono').value;

  try {
    const res = await fetch('/api/vendedores', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ nombre, telefono })
    });
    const result = await res.json();
    if (result.success) {
      cerrarModalNuevoVendedor();
      await cargarVendedores();
      await cargarDashboard();
    }
  } catch (error) {
    alert('Error al registrar vendedor: ' + error.message);
  }
}

async function eliminarVendedor(id, nombre) {
  if (!confirm(`¿Estás seguro de eliminar a "${nombre}"? Sus tickets quedarán libres de vendedor.`)) {
    return;
  }
  try {
    const res = await fetch(`/api/vendedores/${id}`, { method: 'DELETE' });
    const result = await res.json();
    if (result.success) {
      await cargarVendedores();
      await cargarDashboard();
      await cargarTickets();
    }
  } catch (error) {
    alert('Error al eliminar vendedor: ' + error.message);
  }
}

// ==========================================
// GESTIÓN DE TICKETS
// ==========================================
async function cargarTickets() {
  try {
    const estado = document.getElementById('filtroEstadoPago')?.value || 'todos';
    const vendedor_id = document.getElementById('filtroVendedor')?.value || 'todos';
    const entrega = document.getElementById('filtroEntrega')?.value || 'todos';
    const q = document.getElementById('filtroBuscar')?.value || '';

    const params = new URLSearchParams({ estado, vendedor_id, entrega, q });
    const res = await fetch(`/api/tickets?${params.toString()}`);
    currentTickets = await res.json();

    document.getElementById('conteoFiltrados').innerText = `Mostrando ${currentTickets.length} tickets`;

    if (modoVista === 'grid') {
      renderizarTicketsGrid(currentTickets);
    } else {
      renderizarTicketsTabla(currentTickets);
    }

    if (window.lucide) lucide.createIcons();
  } catch (error) {
    console.error('Error al cargar tickets:', error);
  }
}

function aplicarFiltrosTickets() {
  cargarTickets();
}

function setModoVista(modo) {
  modoVista = modo;
  const btnGrid = document.getElementById('btnVistaGrid');
  const btnTabla = document.getElementById('btnVistaTabla');
  const contGrid = document.getElementById('vistaCuadricula');
  const contTabla = document.getElementById('vistaTablaContainer');

  if (modo === 'grid') {
    btnGrid.className = 'px-3 py-1.5 rounded-lg text-xs font-bold bg-emerald-100 text-emerald-800 border border-emerald-200 flex items-center gap-1.5 transition';
    btnTabla.className = 'px-3 py-1.5 rounded-lg text-xs font-medium text-slate-600 hover:bg-slate-100 border border-slate-200 flex items-center gap-1.5 transition';
    contGrid.classList.remove('hidden');
    contTabla.classList.add('hidden');
    renderizarTicketsGrid(currentTickets);
  } else {
    btnTabla.className = 'px-3 py-1.5 rounded-lg text-xs font-bold bg-emerald-100 text-emerald-800 border border-emerald-200 flex items-center gap-1.5 transition';
    btnGrid.className = 'px-3 py-1.5 rounded-lg text-xs font-medium text-slate-600 hover:bg-slate-100 border border-slate-200 flex items-center gap-1.5 transition';
    contTabla.classList.remove('hidden');
    contGrid.classList.add('hidden');
    renderizarTicketsTabla(currentTickets);
  }
  if (window.lucide) lucide.createIcons();
}

function renderizarTicketsGrid(tickets) {
  const container = document.getElementById('vistaCuadricula');
  if (!tickets || tickets.length === 0) {
    container.innerHTML = '<div class="col-span-full py-12 text-center text-slate-400">No se encontraron tickets con los filtros actuales.</div>';
    return;
  }

  container.innerHTML = tickets.map(t => {
    let bgClass = 'bg-white border-slate-200 hover:border-slate-300 text-slate-700';
    let badgeClass = 'bg-slate-100 text-slate-600';
    let estadoTexto = 'Libre';

    if (t.estado_pago === 'pagado') {
      bgClass = 'bg-emerald-50 border-emerald-300 text-emerald-950 shadow-sm';
      badgeClass = 'bg-emerald-600 text-white';
      estadoTexto = 'Pagado';
    } else if (t.estado_pago === 'pendiente') {
      bgClass = 'bg-amber-50 border-amber-300 text-amber-950 shadow-sm';
      badgeClass = 'bg-amber-500 text-white';
      estadoTexto = 'Pendiente';
    } else if (t.estado_pago === 'parcial') {
      bgClass = 'bg-blue-50 border-blue-300 text-blue-950 shadow-sm';
      badgeClass = 'bg-blue-500 text-white';
      estadoTexto = 'Parcial';
    }

    if (t.premio_asignado) {
      bgClass = 'bg-purple-50 border-purple-400 text-purple-950 shadow-md ring-2 ring-purple-400';
      badgeClass = 'bg-purple-600 text-white';
      estadoTexto = '🏆 Ganador';
    }

    const compradorAbrev = t.comprador_nombre ? t.comprador_nombre.split(' ')[0] : (t.vendedor_nombre ? `Resp: ${t.vendedor_nombre.split(' ')[0]}` : 'Libre');

    return `
      <div onclick="abrirModalTicket(${t.numero})" 
           class="ticket-card cursor-pointer p-3 rounded-xl border ${bgClass} flex flex-col justify-between select-none relative group">
        
        <div class="flex items-center justify-between">
          <span class="text-base font-black font-heading tracking-tight">#${padNumero(t.numero)}</span>
          <span class="text-[9px] font-bold px-1.5 py-0.5 rounded ${badgeClass}">${estadoTexto}</span>
        </div>

        <div class="mt-2">
          <p class="text-[11px] font-bold truncate leading-tight">${escapeHtml(compradorAbrev)}</p>
          <p class="text-[9px] text-slate-400 truncate mt-0.5">${escapeHtml(t.vendedor_nombre || 'Sin vendedor')}</p>
        </div>

        ${t.estado_entrega === 'entregado' ? `
          <div class="mt-1 flex items-center gap-1 text-[9px] text-emerald-700 font-bold">
            <i data-lucide="check" class="w-3 h-3"></i> Entregado
          </div>
        ` : ''}
      </div>
    `;
  }).join('');
}

function renderizarTicketsTabla(tickets) {
  const tbody = document.getElementById('tablaTicketsBody');
  if (!tickets || tickets.length === 0) {
    tbody.innerHTML = '<tr><td colspan="9" class="py-8 text-center text-slate-400">No hay tickets registrados con estos filtros.</td></tr>';
    return;
  }

  tbody.innerHTML = tickets.map(t => {
    let badgeEstado = '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-slate-100 text-slate-600">Disponible</span>';
    if (t.estado_pago === 'pagado') badgeEstado = '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-100 text-emerald-800">Pagado (100%)</span>';
    if (t.estado_pago === 'pendiente') badgeEstado = '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-amber-100 text-amber-800">Pendiente</span>';
    if (t.estado_pago === 'parcial') badgeEstado = '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-blue-100 text-blue-800">Parcial</span>';

    let badgeEntrega = '<span class="text-slate-400">-</span>';
    if (t.estado_entrega === 'pendiente') badgeEntrega = '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-amber-100 text-amber-800">Por Entregar</span>';
    if (t.estado_entrega === 'en_camino') badgeEntrega = '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-blue-100 text-blue-800">En Reparto</span>';
    if (t.estado_entrega === 'entregado') badgeEntrega = '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-100 text-emerald-800">Entregado</span>';

    return `
      <tr class="hover:bg-slate-50 transition border-b border-slate-100">
        <td class="py-3 px-4 font-black font-heading text-slate-800">#${padNumero(t.numero)}</td>
        <td class="py-3 px-4">${badgeEstado}</td>
        <td class="py-3 px-4 font-semibold text-slate-800">${escapeHtml(t.comprador_nombre || '---')}</td>
        <td class="py-3 px-4 text-slate-500">${escapeHtml(t.comprador_telefono || '---')}</td>
        <td class="py-3 px-4">${escapeHtml(t.vendedor_nombre || 'Sin Asignar')}</td>
        <td class="py-3 px-4 font-bold text-slate-700">${formatearMoneda(t.monto_pagado)}</td>
        <td class="py-3 px-4 text-slate-500">${formatearFecha(t.fecha_limite_pago) || '---'}</td>
        <td class="py-3 px-4">${badgeEntrega}</td>
        <td class="py-3 px-4 text-right">
          <button onclick="abrirModalTicket(${t.numero})" class="px-2.5 py-1 bg-emerald-50 hover:bg-emerald-100 text-emerald-700 rounded-md font-bold text-xs transition">
            Editar / Cobro
          </button>
        </td>
      </tr>
    `;
  }).join('');
}

// ==========================================
// MODAL TICKET (DETALLE & EDICIÓN)
// ==========================================
async function abrirModalTicket(numero) {
  try {
    const res = await fetch(`/api/tickets/${numero}`);
    const ticket = await res.json();
    ticketSeleccionado = ticket;

    document.getElementById('modalTicketNumero').innerText = `#${padNumero(ticket.numero)}`;
    document.getElementById('modalTicketSubtitulo').innerText = ticket.comprador_nombre ? `Comprador: ${ticket.comprador_nombre}` : 'Ticket Disponible';
    document.getElementById('ticketInputNumero').value = ticket.numero;

    document.getElementById('ticketEstadoPago').value = ticket.estado_pago || 'disponible';
    document.getElementById('ticketVendedorId').value = ticket.vendedor_id || '';
    document.getElementById('ticketCompradorNombre').value = ticket.comprador_nombre || '';
    document.getElementById('ticketCompradorTelefono').value = ticket.comprador_telefono || '';
    document.getElementById('ticketCompradorDireccion').value = ticket.comprador_direccion || '';
    document.getElementById('ticketMontoPagado').value = ticket.monto_pagado || 0;
    document.getElementById('ticketMetodoPago').value = ticket.metodo_pago || 'efectivo';
    document.getElementById('ticketFechaLimitePago').value = ticket.fecha_limite_pago || '';
    
    document.getElementById('ticketEstadoEntrega').value = ticket.estado_entrega || 'no_aplica';
    document.getElementById('ticketResponsableEntrega').value = ticket.responsable_entrega || '';
    document.getElementById('ticketFechaEntregaProgramada').value = ticket.fecha_entrega_programada || '';

    document.getElementById('modalTicket').classList.remove('hidden');
    if (window.lucide) lucide.createIcons();
  } catch (error) {
    alert('Error al abrir ticket: ' + error.message);
  }
}

function cerrarModalTicket() {
  document.getElementById('modalTicket').classList.add('hidden');
  ticketSeleccionado = null;
}

function actualizarCamposPorEstadoPago() {
  const estado = document.getElementById('ticketEstadoPago').value;
  const precio = parseFloat(currentConfig.precio_ticket || '1000');
  const inputMonto = document.getElementById('ticketMontoPagado');

  if (estado === 'pagado') {
    inputMonto.value = precio;
  } else if (estado === 'disponible') {
    inputMonto.value = 0;
  }
}

async function guardarTicket(e) {
  e.preventDefault();
  const numero = document.getElementById('ticketInputNumero').value;

  const datos = {
    estado_pago: document.getElementById('ticketEstadoPago').value,
    vendedor_id: document.getElementById('ticketVendedorId').value || null,
    comprador_nombre: document.getElementById('ticketCompradorNombre').value || null,
    comprador_telefono: document.getElementById('ticketCompradorTelefono').value || null,
    comprador_direccion: document.getElementById('ticketCompradorDireccion').value || null,
    monto_pagado: parseFloat(document.getElementById('ticketMontoPagado').value || 0),
    metodo_pago: document.getElementById('ticketMetodoPago').value,
    fecha_limite_pago: document.getElementById('ticketFechaLimitePago').value || null,
    estado_entrega: document.getElementById('ticketEstadoEntrega').value,
    responsable_entrega: document.getElementById('ticketResponsableEntrega').value || null,
    fecha_entrega_programada: document.getElementById('ticketFechaEntregaProgramada').value || null,
  };

  try {
    const res = await fetch(`/api/tickets/${numero}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(datos)
    });
    const result = await res.json();
    if (result.success) {
      cerrarModalTicket();
      await cargarDashboard();
      await cargarTickets();
      await cargarVendedores();
    }
  } catch (error) {
    alert('Error al guardar ticket: ' + error.message);
  }
}

async function liberarTicketActual() {
  if (!ticketSeleccionado) return;
  if (!confirm(`¿Deseas liberar el ticket #${ticketSeleccionado.numero} y borrar los datos de comprador para dejarlo libre?`)) {
    return;
  }

  try {
    const res = await fetch(`/api/tickets/${ticketSeleccionado.numero}/liberar`, { method: 'POST' });
    const result = await res.json();
    if (result.success) {
      cerrarModalTicket();
      await cargarDashboard();
      await cargarTickets();
      await cargarVendedores();
    }
  } catch (error) {
    alert('Error al liberar ticket: ' + error.message);
  }
}

function abrirWhatsAppTicket() {
  const tel = document.getElementById('ticketCompradorTelefono').value.replace(/[^0-9]/g, '');
  const nombre = document.getElementById('ticketCompradorNombre').value || 'estimado/a';
  const num = document.getElementById('ticketInputNumero').value;
  const precio = formatearMoneda(currentConfig.precio_ticket);
  const estado = document.getElementById('ticketEstadoPago').value;

  if (!tel) {
    alert('Ingresa primero un número de teléfono con código de país/área.');
    return;
  }

  let mensaje = `Hola ${nombre}, te contacto respecto a tu número #${padNumero(num)} de la *${currentConfig.nombre_rifa}* (Precio: ${precio}).`;
  if (estado === 'pendiente') {
    mensaje += ` Te recordamos que la fecha límite de pago es pronto. ¿Pudiste realizar la transferencia o prefieres abonar en efectivo? ¡Muchas gracias!`;
  } else {
    mensaje += ` ¡Muchas gracias por tu compra y apoyo! Ya estás registrado para el gran sorteo del día ${formatearFecha(currentConfig.fecha_sorteo)}. ¡Muchos éxitos!`;
  }

  window.open(`https://wa.me/${tel}?text=${encodeURIComponent(mensaje)}`, '_blank');
}

// ==========================================
// ASIGNACIÓN MASIVA DE RANGOS
// ==========================================
function abrirModalAsignarRango() {
  document.getElementById('rangoDesde').value = 1;
  document.getElementById('rangoHasta').value = currentConfig.total_tickets || 50;
  document.getElementById('modalAsignarRango').classList.remove('hidden');
}

function cerrarModalAsignarRango() {
  document.getElementById('modalAsignarRango').classList.add('hidden');
}

async function ejecutarAsignacionRango(e) {
  e.preventDefault();
  const desde = document.getElementById('rangoDesde').value;
  const hasta = document.getElementById('rangoHasta').value;
  const vendedor_id = document.getElementById('rangoVendedorId').value;

  try {
    const res = await fetch('/api/tickets/asignar-rango', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ desde, hasta, vendedor_id })
    });
    const result = await res.json();
    if (result.success) {
      alert(`¡Listo! Se actualizaron ${result.modificados} tickets.`);
      cerrarModalAsignarRango();
      await cargarDashboard();
      await cargarTickets();
      await cargarVendedores();
    }
  } catch (error) {
    alert('Error al asignar rango: ' + error.message);
  }
}

// ==========================================
// COMPROBANTE / RECIBO IMPRIMIBLE
// ==========================================
function imprimirReciboTicketActual() {
  if (!ticketSeleccionado) return;
  const t = ticketSeleccionado;

  document.getElementById('reciboTituloRifa').innerText = currentConfig.nombre_rifa || 'Rifa de Alimentos';
  document.getElementById('reciboPremios').innerText = currentConfig.descripcion_premios || 'Canasta Familiar';
  document.getElementById('reciboNumero').innerText = `#${padNumero(t.numero)}`;
  document.getElementById('reciboBadgeEstado').innerText = (t.estado_pago || 'DISPONIBLE').toUpperCase();
  document.getElementById('reciboComprador').innerText = t.comprador_nombre || 'Sin registrar';
  document.getElementById('reciboTelefono').innerText = t.comprador_telefono || '---';
  document.getElementById('reciboVendedor').innerText = t.vendedor_nombre || 'Administración';
  document.getElementById('reciboValor').innerText = formatearMoneda(currentConfig.precio_ticket);
  document.getElementById('reciboAbonado').innerText = formatearMoneda(t.monto_pagado);
  document.getElementById('reciboFechaSorteo').innerText = formatearFecha(currentConfig.fecha_sorteo) || 'A definir';
  document.getElementById('reciboLugarEntrega').innerText = currentConfig.lugar_entrega || 'A coordinar';
  document.getElementById('reciboHash').innerText = `AUT-${padNumero(t.numero)}-${Date.now().toString().slice(-6)}`;

  document.getElementById('reciboModal').classList.remove('hidden');
  if (window.lucide) lucide.createIcons();
}

function cerrarModalRecibo() {
  document.getElementById('reciboModal').classList.add('hidden');
}

// ==========================================
// ENTREGAS DE ALIMENTOS
// ==========================================
async function cargarEntregas() {
  try {
    const res = await fetch('/api/tickets?estado=todos&entrega=todos');
    const todos = await res.json();
    
    // Filtrar los que tienen comprador o premio asignado
    const paraEntrega = todos.filter(t => t.estado_pago !== 'disponible');

    const tbody = document.getElementById('tablaEntregasBody');
    if (paraEntrega.length === 0) {
      tbody.innerHTML = '<tr><td colspan="8" class="py-8 text-center text-slate-400">No hay ventas registradas para entrega.</td></tr>';
      return;
    }

    tbody.innerHTML = paraEntrega.map(t => {
      let badgeEstado = '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-slate-100 text-slate-600">No Aplica</span>';
      if (t.estado_entrega === 'pendiente') badgeEstado = '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-amber-100 text-amber-800">Pendiente de Entrega</span>';
      if (t.estado_entrega === 'en_camino') badgeEstado = '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-blue-100 text-blue-800">En Reparto</span>';
      if (t.estado_entrega === 'entregado') badgeEstado = '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-100 text-emerald-800">Entregado</span>';

      return `
        <tr class="hover:bg-slate-50 transition border-b border-slate-100">
          <td class="py-3 px-4 font-black font-heading text-slate-800">#${padNumero(t.numero)}</td>
          <td class="py-3 px-4 font-semibold text-slate-800">${escapeHtml(t.comprador_nombre || '---')}</td>
          <td class="py-3 px-4 text-slate-500">${escapeHtml(t.comprador_telefono || '---')}</td>
          <td class="py-3 px-4 text-slate-600">${escapeHtml(t.comprador_direccion || 'A convenir')}</td>
          <td class="py-3 px-4 font-medium text-emerald-800">${escapeHtml(t.responsable_entrega || t.vendedor_nombre || 'Administración')}</td>
          <td class="py-3 px-4 text-slate-500">${formatearFecha(t.fecha_entrega_programada) || 'Por definir'}</td>
          <td class="py-3 px-4">${badgeEstado}</td>
          <td class="py-3 px-4 text-right">
            ${t.estado_entrega !== 'entregado' ? `
              <button onclick="confirmarEntrega(${t.numero})" class="px-2.5 py-1 bg-emerald-600 hover:bg-emerald-700 text-white rounded font-bold text-xs transition">
                Marcar Entregado
              </button>
            ` : `
              <span class="text-emerald-700 text-xs font-bold flex items-center justify-end gap-1">
                <i data-lucide="check-check" class="w-4 h-4"></i> Listo
              </span>
            `}
          </td>
        </tr>
      `;
    }).join('');

    if (window.lucide) lucide.createIcons();
  } catch (error) {
    console.error('Error al cargar entregas:', error);
  }
}

async function confirmarEntrega(numero) {
  if (!confirm(`¿Confirmar que los alimentos del Ticket #${padNumero(numero)} han sido entregados con éxito?`)) {
    return;
  }

  try {
    const hoy = new Date().toISOString().split('T')[0];
    const res = await fetch(`/api/tickets/${numero}`);
    const ticket = await res.json();

    ticket.estado_entrega = 'entregado';
    ticket.fecha_entrega_real = hoy;

    const updateRes = await fetch(`/api/tickets/${numero}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(ticket)
    });
    const result = await updateRes.json();
    if (result.success) {
      await cargarEntregas();
      await cargarDashboard();
    }
  } catch (error) {
    alert('Error al confirmar entrega: ' + error.message);
  }
}

// ==========================================
// SORTEO TRANSPARENTE
// ==========================================
async function prepararSorteo() {
  try {
    const res = await fetch('/api/sorteo/candidatos');
    const candidatos = await res.json();
    document.getElementById('sorteoCandidatosCount').innerText = `${candidatos.length} tickets 100% pagados habilitados para participar`;
  } catch (error) {
    console.error('Error al preparar sorteo:', error);
  }
}

async function ejecutarSorteo() {
  if (sorteoAnimando) return;

  try {
    const res = await fetch('/api/sorteo/candidatos');
    const candidatos = await res.json();

    if (!candidatos || candidatos.length === 0) {
      alert('¡No hay tickets vendidos y pagados todavía! Se necesita al menos 1 ticket pagado para sortear.');
      return;
    }

    sorteoAnimando = true;
    const btn = document.getElementById('btnLanzarSorteo');
    btn.disabled = true;
    btn.classList.add('opacity-50', 'cursor-not-allowed');

    const displayNum = document.getElementById('animacionNumeroGanador');
    const displayInfo = document.getElementById('infoGanadorNombre');

    // Elegir ganador al azar entre los pagados
    const indiceGanador = Math.floor(Math.random() * candidatos.length);
    const ganador = candidatos[indiceGanador];

    let velocidad = 50;
    let duracion = 3200; // 3.2 segundos
    let inicio = Date.now();

    const intervalo = setInterval(() => {
      const tiempoPasado = Date.now() - inicio;
      // Número aleatorio rápido durante la animación
      const randomTicket = candidatos[Math.floor(Math.random() * candidatos.length)];
      displayNum.innerText = `#${padNumero(randomTicket.numero)}`;
      displayInfo.innerText = `Revisando talón de: ${randomTicket.comprador_nombre || 'Anónimo'}...`;

      if (tiempoPasado >= duracion) {
        clearInterval(intervalo);
        // Mostrar ganador final
        displayNum.innerText = `#${padNumero(ganador.numero)}`;
        displayInfo.innerHTML = `🎉 ¡GANADOR: <span class="text-amber-300 font-bold">${escapeHtml(ganador.comprador_nombre || 'Sin nombre')}</span>! (Vendido por: ${escapeHtml(ganador.vendedor_nombre || 'Administración')})`;

        // Lanzar Confeti
        if (window.confetti) {
          confetti({
            particleCount: 120,
            spread: 80,
            origin: { y: 0.6 }
          });
        }

        // Registrar en backend
        registrarGanadorBackend(ganador);

        sorteoAnimando = false;
        btn.disabled = false;
        btn.classList.remove('opacity-50', 'cursor-not-allowed');
      }
    }, velocidad);

  } catch (error) {
    alert('Error al ejecutar sorteo: ' + error.message);
    sorteoAnimando = false;
  }
}

async function registrarGanadorBackend(ganador) {
  const premio = document.getElementById('sorteoPremioNombre').value;
  const responsable = document.getElementById('sorteoResponsableEntrega').value;

  try {
    const res = await fetch('/api/sorteo/realizar', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        numero: ganador.numero,
        premio: premio,
        responsable_entrega: responsable,
        fecha_entrega_programada: currentConfig.fecha_sorteo
      })
    });
    const result = await res.json();
    if (result.success) {
      await cargarHistorialSorteo();
      await cargarDashboard();
    }
  } catch (error) {
    console.error('Error al registrar ganador:', error);
  }
}

async function cargarHistorialSorteo() {
  try {
    const res = await fetch('/api/sorteo/historial');
    const historial = await res.json();

    const container = document.getElementById('listaHistorialSorteos');
    if (!historial || historial.length === 0) {
      container.innerHTML = '<p class="text-slate-400 py-4 text-center">Aún no se han realizado sorteos.</p>';
      return;
    }

    container.innerHTML = historial.map(h => `
      <div class="py-3 flex items-center justify-between gap-3">
        <div class="flex items-center gap-3">
          <div class="w-10 h-10 rounded-xl bg-amber-100 text-amber-900 font-black font-heading flex items-center justify-center text-sm border border-amber-200">
            #${padNumero(h.numero_ganador)}
          </div>
          <div>
            <h4 class="font-bold text-slate-800">${escapeHtml(h.ganador_nombre || 'Sin nombre')}</h4>
            <p class="text-[11px] text-slate-500">${escapeHtml(h.premio)} • Vendido por: ${escapeHtml(h.vendedor_nombre || '---')}</p>
          </div>
        </div>
        <div class="text-right text-[11px] text-slate-400">
          ${formatearFecha(h.fecha_sorteo)}
        </div>
      </div>
    `).join('');
  } catch (error) {
    console.error('Error al cargar historial sorteo:', error);
  }
}

// ==========================================
// UTILIDADES
// ==========================================
function padNumero(num, size = 3) {
  let s = String(num);
  while (s.length < size) s = '0' + s;
  return s;
}

function formatearMoneda(monto) {
  const num = parseFloat(monto || 0);
  const simbolo = currentConfig.moneda || '$';
  return `${simbolo}${num.toLocaleString('es-ES', { minimumFractionDigits: 0, maximumFractionDigits: 2 })}`;
}

function formatearFecha(str) {
  if (!str) return '';
  const partes = str.split('T')[0].split('-');
  if (partes.length === 3) {
    return `${partes[2]}/${partes[1]}/${partes[0]}`;
  }
  return str;
}

function escapeHtml(text) {
  if (!text) return '';
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}
