import './styles/global.css';
import { apiRequest } from './api/api.js';
import { showFinance } from './finance.js';
import { fuels, labels, modules } from './modules.js';

import { brand, button, control, currency, feedback, heading, icon, node, statusBadge } from './ui.js';
import { shell, clearShellKeyboard } from './shell.js';
import { renderDashboard } from './dashboard.js';
import { showVehicle } from './vehicles.js';
import { operationalSummary } from './operations.js';
import { showAdmin } from './admin.js';
import { showDriver } from './drivers.js';

const root = document.querySelector('#app');
let session;
let demo = false;
let navigation = 0;
let current = 'dashboard';
let quickAction;
let recordDetail;
let alertsSnapshot;

const format = (key, value) => {
  if (value == null) return '—';
  if (['valor', 'valor_total'].includes(key)) return currency.format(value);
  if (key === 'ativo') return value ? 'Ativo' : 'Inativo';
  if (['data', 'vencimento'].includes(key) && /^\d{4}-\d{2}-\d{2}$/.test(value)) return value.split('-').reverse().join('/');
  return String(value);
};

async function request(path, options) {
  const activeSession = session;
  try {
    return await apiRequest(path, { ...options, token: activeSession?.token });
  } catch (error) {
    if (error.status === 401 && activeSession && session === activeSession) {
      session = undefined;
      alertsSnapshot = undefined;
      showLogin();
    }
    throw error;
  }
}

function formField([key, label, kind = 'text', optional], vehicles = [], drivers = []) {
  if (kind === 'fuel-list') {
    return node('fieldset', { className: 'fuel-options' }, node('legend', { textContent: label }),
      fuels.map((value) => node('label', {}, node('input', { type: 'checkbox', name: key, value }), value)),
      node('small', { className: 'muted', textContent: 'Deixe em branco para aceitar qualquer combustível disponível.' }));
  }
  const options = kind === 'plate' ? vehicles.map((v) => [v.placa, v.placa + ' · ' + v.modelo])
    : kind === 'driver' ? drivers.map((d) => [d.cpf, d.nome])
      : Array.isArray(kind) ? kind.map((value) => [value, value]) : null;
  const input = options
    ? node('select', { name: key, required: !optional },
      node('option', { value: '', textContent: 'Selecione' }),
      options.map(([value, textContent]) => node('option', { value, textContent })))
    : node('input', { name: key, required: !optional, type: kind });
  if (kind === 'number') {
    input.step = 'any';
    input.min = '0';
  }
  return node('label', {}, label, input);
}

function showLogin() {
  clearShellKeyboard();
  document.querySelectorAll('dialog[open]').forEach((dialog) => dialog.close());
  const login = formField(['login', 'Usuário']);
  const password = formField(['senha', 'Senha', 'password']);
  login.lastChild.autocomplete = 'username';
  const secret = password.lastChild;
  secret.autocomplete = 'current-password';
  const reveal = control('Mostrar senha', 'Eye', () => {
    secret.type = secret.type === 'password' ? 'text' : 'password';
    const hidden = secret.type === 'password';
    const label = hidden ? 'Mostrar senha' : 'Ocultar senha';
    reveal.title = label;
    reveal.setAttribute('aria-label', label);
    reveal.replaceChildren(icon(hidden ? 'Eye' : 'EyeOff'));
  }, 'quiet', true);
  const passwordField = node('div', { className: 'password-field' }, password, reveal);
  const submit = node('button', { type: 'submit', className: 'primary', textContent: 'Entrar' });
  const status = node('div');
  const form = node('form', {}, login, passwordField, submit, status);
  form.onsubmit = async (event) => {
    event.preventDefault();
    submit.disabled = true;
    status.replaceChildren();
    try {
      session = await apiRequest('/auth/login', { method: 'POST', data: Object.fromEntries(new FormData(form)) });
      current = 'dashboard';
      showShell();
    } catch (error) {
      status.append(feedback(error.message, true));
    } finally {
      submit.disabled = false;
    }
  };
  root.replaceChildren(node('div', { className: 'login' },
    node('section', { className: 'login-form' }, brand(),
      node('div', { className: 'login-content' },
        node('h1', { textContent: 'Acesse sua operação' }),
        node('p', { className: 'muted', textContent: 'Use sua conta para abrir o FleetFlow.' }),
        demo ? feedback('Ambiente demonstrativo · dados sintéticos') : null, form,
        node('a', { href: '/apresentacao.html', textContent: 'Conheça o FleetFlow' }))),
    node('section', { className: 'login-brand' },
      node('div', { className: 'login-art', ariaHidden: 'true' },
        icon('Route', 260), node('span', { className: 'art-marker' }, icon('Truck', 44))),
      node('div', {}, node('p', { className: 'eyebrow', textContent: 'FLEET INTELLIGENCE' }),
        node('h2', { textContent: 'Cada veículo. Cada custo. Uma visão.' }),
        node('p', { textContent: 'Controle viagens, manutenção e despesas em um só lugar.' })))));
}

function navigate(key, action = false, detail = null) {
  current = key;
  quickAction = action;
  recordDetail = detail;
  showShell();
  window.scrollTo(0, 0);
}

function showShell() {
  const writable = ['administrador', 'gestor', 'operador'].includes(session.perfil);
  if (session.perfil === 'motorista') current = 'perfil';
  const action = writable ? (key) => navigate(key, true) : null;
  const app = shell({ session, current, demo, request, navigate, action, logout: async (event) => {
    const target = event.currentTarget;
    target.disabled = true;
    try {
      await request('/auth/session', { method: 'DELETE' });
      session = undefined;
      alertsSnapshot = undefined;
      showLogin();
    } catch (error) {
      if (session) app.main.prepend(feedback(error.message, true));
    } finally {
      target.disabled = false;
    }
  } });
  root.replaceChildren(app.layout);
  if (alertsSnapshot) app.setAlerts(alertsSnapshot);
  loadPage(app, writable, action);
}

async function loadPage({ main, setAlerts }, writable, action) {
  const id = ++navigation;
  const key = current;
  const config = modules[key];
  const titles = { custos: 'Custos e relatórios', administracao: 'Administração', perfil: 'Minha conta' };
  const title = node('h1', { textContent: config?.title ?? titles[key] ?? 'Visão geral' });
  const loading = node('div', { className: 'skeleton', ariaLabel: 'Carregando informações' });
  loading.setAttribute('role', 'status');
  const content = node('section', { className: 'page-content' }, loading);
  if (key !== 'dashboard') main.append(node('div', { className: 'page-heading' }, title));
  main.append(content);
  try {
    if (key === 'perfil') {
      content.replaceChildren(feedback('Aguarde a vinculação da sua conta a um cadastro de motorista.'));
      return;
    }
    if (key === 'administracao') {
      showAdmin(content, { formField, request, login: session.login });
      return;
    }
    if (key === 'custos') {
      const vehicles = await request('/veiculos/');
      if (id === navigation && session) {
        showFinance(content, vehicles, request, { node, button, feedback, formField, currency });
      }
      return;
    }
    if (key === 'dashboard') {
      const data = await request('/dashboard/');
      if (id === navigation && session) {
        alertsSnapshot = renderDashboard(content, { data, navigate, action });
        setAlerts(alertsSnapshot);
      }
      return;
    }
    const data = await request('/' + key + '/');
    if (id !== navigation || !session) return;
    content.replaceChildren();
    const vehicles = key === 'veiculos' ? data : await request('/veiculos/');
    if (id !== navigation || !session) return;
    if (recordDetail && (key === 'veiculos' || key === 'motoristas')) {
      const record = data.find((item) => item.id === recordDetail);
      const identifier = key === 'veiculos' ? record?.placa : record?.cpf;
      const fields = key === 'veiculos' ? [['marca', 'Marca'], ['modelo', 'Modelo'],
        ['combustiveis', 'Combustíveis permitidos', 'fuel-list']] :
        [['nome', 'Nome'], ['cnh', 'CNH'], ['categoria_cnh', 'Categoria da CNH']];
      const edit = writable && record ? () => showEditor(content, key,
        ['Editar cadastro', '/' + encodeURIComponent(identifier) + '/cadastro', 'PATCH', fields],
        vehicles, null, record) : null;
      await (key === 'veiculos' ? showVehicle : showDriver)(content, record, request, () => navigate(key), edit);
      return;
    }
    showModule(content, key, config, data, vehicles, writable);
    if (writable && quickAction && config.actions.length) {
      quickAction = false;
      showEditor(content, key, config.actions[0], vehicles);
    }
  } catch (error) {
    if (id === navigation && session) content.replaceChildren(feedback(error.message, true), button('Tentar novamente', showShell));
  }
}

function showModule(content, key, config, data, vehicles, writable) {
  const tableArea = node('div', { className: 'table-area' });
  const actions = node('div', { className: 'actions' });
  const search = node('input', { type: 'search', placeholder: 'Pesquisar registros', ariaLabel: 'Pesquisar registros' });
  const sorting = node('select', { ariaLabel: 'Ordenar registros' },
    node('option', { value: '', textContent: 'Ordem de cadastro (mais recentes)' }),
    config.columns.map((column) => node('option', { value: column, textContent: 'Ordenar por ' + labels[column] })));
  const statusKey = { veiculos: 'ativo', motoristas: 'ativo', documentos: 'situacao',
    manutencoes: 'tipo', 'diario-bordo': 'viagem' }[key];
  const statusOf = (row) => statusKey === 'viagem' ? (row.hora_chegada ? 'Concluída' : 'Em andamento')
    : format(statusKey, row[statusKey]);
  const stateFilter = statusKey ? node('select', { ariaLabel: 'Filtrar por situação' },
    node('option', { value: '', textContent: 'Todas as situações' }),
    [...new Set(data.map(statusOf))].map((status) => node('option', { value: status, textContent: status }))) : null;
  const isTrips = key === 'diario-bordo';
  const mappedVehicles = new Map(vehicles.map((v) => [v.id, v.placa]));
  const valueOf = (row, column) => column === 'veiculo_id'
    ? mappedVehicles.get(row[column]) ?? row[column] : row[column];
  let page = 0;
  function renderTable() {
    const query = search.value.trim().toLocaleLowerCase('pt-BR');
    const rows = data.filter((row) => (!stateFilter?.value || statusOf(row) === stateFilter.value) &&
      config.columns.some((column) => format(column, valueOf(row, column)).toLocaleLowerCase('pt-BR').includes(query)));
    const sort = sorting.value;
    if (sort) rows.sort((a, b) => {
      const left = valueOf(a, sort);
      const right = valueOf(b, sort);
      return typeof left === 'number' && typeof right === 'number' ? left - right
        : String(left ?? '').localeCompare(String(right ?? ''), 'pt-BR');
    });
    else rows.sort((a, b) => (isTrips ? Number(Boolean(a.hora_chegada)) - Number(Boolean(b.hora_chegada)) : 0) || b.id - a.id);
    const total = Math.max(1, Math.ceil(rows.length / 10));
    page = Math.min(page, total - 1);
    const canToggle = writable && config.toggle && session.perfil !== 'operador';
    const head = config.columns.map((column) => node('th', { scope: 'col', textContent: labels[column] }));
    if (isTrips) head.push(node('th', { scope: 'col', textContent: 'Distância' }), node('th', { scope: 'col', textContent: 'Situação' }));
    if (canToggle) head.push(node('th', { scope: 'col', textContent: 'Ações' }));
    const body = rows.slice(page * 10, page * 10 + 10).map((row) => {
      const cells = config.columns.map((column) => {
        const text = format(column, valueOf(row, column));
        const cell = node('td');
        cell.dataset.label = labels[column];
        if (key === 'veiculos' && column === 'placa') cell.append(button(text, () => navigate(key, false, row.id), 'plate-link'));
        else if (key === 'motoristas' && column === 'nome') cell.append(button(text, () => navigate(key, false, row.id), 'text-link'));
        else if (['ativo', 'situacao', 'tipo', 'etapa'].includes(column)) cell.append(statusBadge(text));
        else cell.textContent = text;
        return cell;
      });
      if (isTrips) {
        const cell = node('td', {}, statusBadge(statusOf(row)));
        cell.dataset.label = 'Situação';
        const distance = Number(row.km_chegada) - Number(row.km_saida);
        const completed = row.km_chegada != null;
        const distanceCell = node('td', { textContent: completed ? distance.toLocaleString('pt-BR') + ' km' : '—' });
        distanceCell.dataset.label = 'Distância';
        cells.push(distanceCell, cell);
      }
      if (canToggle) {
        const action = row.ativo ? 'inativar' : 'ativar';
        cells.push(node('td', {}, button(row.ativo ? 'Inativar' : 'Ativar', async (event) => {
          if (!window.confirm(row.ativo ? 'Inativar este cadastro?' : 'Ativar este cadastro?')) return;
          event.currentTarget.disabled = true;
          try {
            await request('/' + key + '/' + encodeURIComponent(row[config.toggle]) + '/' + action, { method: 'PATCH' });
            showShell();
          } catch (error) {
            content.prepend(feedback(error.message, true));
            renderTable();
          }
        })));
      }
      return node('tr', {}, cells);
    });
    tableArea.replaceChildren(rows.length
      ? node('table', { className: 'responsive-table' }, node('thead', {}, node('tr', {}, head)), node('tbody', {}, body))
      : feedback(query || stateFilter?.value ? 'Nenhum registro corresponde aos filtros.' : 'Nenhum registro cadastrado.'));
    if (total > 1) {
      const previous = button('Anterior', () => { page--; renderTable(); });
      previous.disabled = page === 0;
      const next = button('Próxima', () => { page++; renderTable(); });
      next.disabled = page === total - 1;
      tableArea.append(node('div', { className: 'pagination' }, previous, (page + 1) + ' / ' + total, next));
    }
  }
  search.oninput = sorting.onchange = () => { page = 0; renderTable(); };
  if (stateFilter) stateFilter.onchange = () => { page = 0; renderTable(); };
  actions.append(search, stateFilter ?? '', sorting);
  if (writable) {
    config.actions.forEach((action) => actions.append(button(action[0],
      () => showEditor(content, key, action, vehicles), 'primary')));
  }
  const summary = operationalSummary(key, data, request);
  if (summary) content.append(summary);
  if (isTrips) {
    const open = data.filter((row) => !row.hora_chegada);
    content.append(node('section', { className: 'operations-summary panel' }, heading('Viagens em andamento'),
      open.length ? node('div', { className: 'ongoing-trips' }, open.map((row) =>
        node('div', { className: 'trip-row' }, icon('Route'),
          node('strong', { textContent: mappedVehicles.get(row.veiculo_id) ?? String(row.veiculo_id) }),
          node('span', { textContent: 'Saída às ' + row.hora_saida }),
          writable ? button('Registrar retorno', () => showEditor(content, key, config.actions[1], vehicles, row.veiculo_id), 'quiet') : null)))
        : feedback('Nenhum veículo está com retorno pendente.')));
  }
  content.append(node('article', { className: 'panel list-panel' }, actions, tableArea));
  renderTable();
}

async function showEditor(content, key, [title, path, method, fields], vehicles, vehicleId, initial = {}) {
  if (content.querySelector('dialog')) return;
  const dialog = node('dialog');
  dialog.setAttribute('aria-label', title);
  dialog.addEventListener('close', () => dialog.remove());
  content.append(dialog);
  dialog.append(feedback('Carregando formulário…'));
  dialog.showModal();
  try {
    const drivers = fields.some((field) => field[2] === 'driver') ? await request('/motoristas/') : [];
    const status = node('div');
    const submit = node('button', { type: 'submit', textContent: 'Salvar', className: 'primary' });
    const form = node('form', {}, fields.map((field) => formField(field, vehicles, drivers)),
      node('div', { className: 'actions' }, submit, button('Cancelar', () => dialog.close())), status);
    dialog.replaceChildren(heading(title), form);
    for (const [field, , kind] of fields) {
      if (initial[field] == null) continue;
      if (kind === 'fuel-list') {
        form.querySelectorAll('input[name="combustiveis"]').forEach((option) => {
          option.checked = initial[field].includes(option.value);
        });
      } else {
        form.elements[field].value = initial[field];
      }
    }
    const plate = form.elements.placa;
    if (plate && vehicleId) plate.value = vehicles.find((vehicle) => vehicle.id === vehicleId)?.placa ?? '';
    if (key === 'abastecimentos') {
      const fuel = form.elements.combustivel;
      const updateVehicleFields = () => {
        const vehicle = vehicles.find((item) => item.placa === plate.value);
        const allowed = vehicle?.combustiveis?.length ? vehicle.combustiveis : fuels;
        const selected = fuel.value;
        fuel.replaceChildren(node('option', { value: '', textContent: 'Selecione' }),
          allowed.map((value) => node('option', { value, textContent: value })));
        fuel.value = allowed.includes(selected) ? selected : allowed.length === 1 ? allowed[0] : '';
        form.elements.km.placeholder = String(vehicle?.km ?? '');
      };
      plate.addEventListener('change', updateVehicleFields);
      updateVehicleFields();
      const estimate = node('output', { className: 'price-estimate' });
      form.insertBefore(estimate, form.querySelector('.actions'));
      form.addEventListener('input', () => {
        const total = Number(form.elements.valor_litro.value) * Number(form.elements.quantidade_litro.value);
        estimate.textContent = total > 0 && Number.isFinite(total) ? 'Total estimado · ' + currency.format(total) : '';
      });
    }
    form.onsubmit = async (event) => {
      event.preventDefault();
      submit.disabled = true;
      const entries = new FormData(form);
      const data = Object.fromEntries(entries);
      fields.forEach(([field, , kind, optional]) => {
        if (kind === 'fuel-list') data[field] = entries.getAll(field);
        else if (optional && !data[field]) delete data[field];
        else if (kind === 'number') data[field] = Number(data[field]);
      });
      try {
        await request('/' + key + path, { method, data });
        dialog.close();
        showShell();
        document.querySelector('main').prepend(feedback('Registro salvo com sucesso.'));
      } catch (error) {
        status.replaceChildren(feedback(error.message, true));
      } finally {
        submit.disabled = false;
      }
    };
  } catch (error) {
    dialog.replaceChildren(feedback(error.message, true), button('Fechar', () => dialog.close()));
  }
}

document.documentElement.dataset.theme = localStorage.getItem('fleetflow-theme') || 'light';
showLogin();
apiRequest('/health').then((health) => {
  demo = health.demo;
  const login = root.querySelector('.login-content');
  if (demo && login) login.querySelector('h1').after(feedback('Ambiente demonstrativo · dados sintéticos'));
}).catch(() => {});
