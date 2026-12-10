import './styles/global.css';
import { apiRequest } from './api/api.js';
import { showFinance } from './finance.js';
import { labels, modules } from './modules.js';

const root = document.querySelector('#app');
const currency = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' });
let session;
let demo = false;
let navigation = 0;
let current = 'dashboard';

function node(tag, options = {}, ...children) {
  const element = document.createElement(tag);
  Object.assign(element, options);
  element.append(...children.flat().filter((child) => child != null));
  return element;
}
const heading = (text) => node('h2', { textContent: text });
const button = (text, action, className = '') =>
  node('button', { textContent: text, onclick: action, className, type: 'button' });
const format = (key, value) => {
  if (value == null) return '—';
  if (['valor', 'valor_total'].includes(key)) return currency.format(value);
  if (key === 'ativo') return value ? 'Ativo' : 'Inativo';
  if (['data', 'vencimento'].includes(key) && /^\d{4}-\d{2}-\d{2}$/.test(value)) return value.split('-').reverse().join('/');
  return String(value);
};

function logo() {
  return node('div', { className: 'brand' }, node('img', { src: '/favicon.svg', alt: '' }), 'FleetFlow');
}

function feedback(text, error = false) {
  const item = node('p', { className: error ? 'message error' : 'message', textContent: text });
  item.setAttribute('role', error ? 'alert' : 'status');
  return item;
}

async function request(path, options) {
  try {
    return await apiRequest(path, { ...options, token: session?.token });
  } catch (error) {
    if (error.status === 401 && session) {
      session = undefined;
      showLogin();
    }
    throw error;
  }
}

function formField([key, label, kind = 'text', optional], vehicles = [], drivers = []) {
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
  const login = formField(['login', 'Usuário']);
  const password = formField(['senha', 'Senha', 'password']);
  login.lastChild.autocomplete = 'username';
  password.lastChild.autocomplete = 'current-password';
  const submit = node('button', { type: 'submit', className: 'primary', textContent: 'Entrar' });
  const status = node('div');
  const form = node('form', {}, login, password, submit, status);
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
    node('section', { className: 'panel' }, logo(), node('h1', { textContent: 'Gestão de frotas' }),
      demo ? feedback('Ambiente demonstrativo · dados sintéticos') : null, form)));
}

function showShell() {
  const writable = ['administrador', 'gestor', 'operador'].includes(session.perfil);
  const pages = [['dashboard', 'Visão geral', '▦'], ...Object.entries(modules)
    .filter(([key]) => writable || key !== 'motoristas')
    .map(([key, config]) => [key, config.title, config.icon]), ['custos', 'Custos e relatórios', '◫']];
  if (session.perfil === 'administrador') pages.push(['administracao', 'Administração', '⚙']);
  const main = node('main', { id: 'content' });
  if (session.perfil === 'motorista') {
    pages.splice(0, pages.length, ['perfil', 'Minha conta', '◎']);
    current = 'perfil';
  }
  const aside = node('aside', {}, logo(), node('nav', { ariaLabel: 'Módulos' },
    pages.map(([key, label, icon]) => {
      const item = button(label, () => { current = key; showShell(); }, 'nav-item');
      item.prepend(node('span', { textContent: icon, ariaHidden: 'true' }));
      if (key === current) item.setAttribute('aria-current', 'page');
      return item;
    })));
  const logout = button('Sair', async () => {
    logout.disabled = true;
    try {
      await request('/auth/session', { method: 'DELETE' });
      session = undefined;
      showLogin();
    } catch (error) {
      if (session) main.prepend(feedback(error.message, true));
    } finally {
      logout.disabled = false;
    }
  });
  root.replaceChildren(node('div', { className: 'layout' }, aside, node('div', { className: 'workspace' },
    node('header', {}, button('Menu', () => {
      aside.hidden = !aside.hidden;
    }), demo ? node('span', { className: 'demo', textContent: 'Ambiente demonstrativo' }) : null,
    node('span', { className: 'profile', textContent: session.login + ' · ' + session.perfil }),
    button('Tema', () => {
      document.documentElement.dataset.theme = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
      localStorage.setItem('fleetflow-theme', document.documentElement.dataset.theme);
    }), logout), main)));
  loadPage(main, writable);
}

async function loadPage(main, writable) {
  const id = ++navigation;
  const key = current;
  const config = modules[key];
  const titles = { custos: 'Custos e relatórios', administracao: 'Administração', perfil: 'Minha conta' };
  const title = node('h1', { textContent: config?.title ?? titles[key] ?? 'Visão geral' });
  const content = node('section', { className: 'page-content' }, feedback('Carregando informações…'));
  main.append(title, content);
  try {
    if (key === 'perfil') {
      content.replaceChildren(feedback('Aguarde a vinculação da sua conta a um cadastro de motorista.'));
      return;
    }
    if (key === 'administracao') {
      showAdmin(content);
      return;
    }
    if (key === 'custos') {
      const vehicles = await request('/veiculos/');
      if (id === navigation && session) {
        showFinance(content, vehicles, request, { node, button, feedback, formField, currency });
      }
      return;
    }
    const data = await request('/' + key + '/');
    if (id !== navigation || !session) return;
    content.replaceChildren();
    if (config) {
      const vehicles = key === 'veiculos' ? data : await request('/veiculos/');
      if (id !== navigation || !session) return;
      showModule(content, key, config, data, vehicles, writable);
    } else {
      const docs = await request('/documentos/');
      if (id === navigation && session) showDashboard(content, data, docs);
    }
  } catch (error) {
    content.replaceChildren(feedback(error.message, true), button('Tentar novamente', showShell));
  }
}

function showAdmin(content) {
  const result = node('div', { className: 'table-area' });
  const status = node('div');
  const submit = node('button', { type: 'submit', className: 'primary', textContent: 'Criar conta' });
  const form = node('form', {},
    formField(['login', 'Usuário']),
    formField(['senha', 'Senha inicial', 'password']),
    formField(['perfil', 'Perfil', ['administrador', 'gestor', 'operador', 'motorista', 'visualizador']]),
    submit, status);
  form.elements.senha.minLength = 12;
  form.elements.senha.maxLength = 128;
  form.elements.senha.autocomplete = 'new-password';
  form.elements.login.maxLength = 100;
  let query = 0;
  async function showTable(kind, offset = 0) {
    const revision = ++query;
    result.replaceChildren(feedback('Carregando informações…'));
    const columns = kind === 'usuarios'
      ? [['login', 'Usuário'], ['perfil', 'Perfil']]
      : [['login', 'Usuário'], ['metodo', 'Método'], ['rota', 'Rota'], ['status', 'Status HTTP'], ['instante', 'Horário']];
    try {
      const rows = await request('/administracao/' + kind + '?limit=21&offset=' + offset);
      if (revision !== query) return;
      const previous = button('Anterior', () => showTable(kind, offset - 20));
      previous.disabled = offset === 0;
      const next = button('Próxima', () => showTable(kind, offset + 20));
      next.disabled = rows.length <= 20;
      const headers = columns.map(([, label]) => node('th', { scope: 'col', textContent: label }));
      const visibleRows = rows.slice(0, 20).map((row) => {
        const cells = columns.map(([key]) => {
          const value = key === 'instante' ? new Date(row[key] * 1000).toLocaleString('pt-BR') : row[key];
          return node('td', { textContent: String(value) });
        });
        return node('tr', {}, cells);
      });
      result.replaceChildren(heading(kind === 'usuarios' ? 'Usuários' : 'Auditoria'),
        rows.length ? node('table', {}, node('thead', {}, node('tr', {}, headers)), node('tbody', {}, visibleRows))
          : feedback('Nenhum registro encontrado.'),
        node('div', { className: 'pagination' }, previous, next));
    } catch (error) {
      if (revision === query) result.replaceChildren(feedback(error.message, true));
    }
  }
  form.onsubmit = async (event) => {
    event.preventDefault();
    submit.disabled = true;
    try {
      await request('/administracao/usuarios', { method: 'POST', data: Object.fromEntries(new FormData(form)) });
      form.reset();
      status.replaceChildren(feedback('Conta criada com sucesso.'));
      await showTable('usuarios');
    } catch (error) {
      status.replaceChildren(feedback(error.message, true));
    } finally {
      submit.disabled = false;
    }
  };
  content.replaceChildren(node('div', { className: 'dashboard-grid' },
    node('article', { className: 'panel' }, heading('Criar usuário'), form),
    node('article', { className: 'panel' },
      node('div', { className: 'actions' },
        button('Usuários', () => showTable('usuarios')), button('Auditoria', () => showTable('auditoria'))),
      result)));
  showTable('usuarios');
}

function showDashboard(content, data, docs) {
  const documentAlerts = {
    vencidos: docs.filter((doc) => doc.situacao === 'Vencido').length,
    proximos: docs.filter((doc) => doc.situacao === 'Próximo').length,
  };
  const alertCount = data.alertas_manutencao.vencidos + data.alertas_manutencao.proximos
    + data.alertas_troca_oleo.vencidos + data.alertas_troca_oleo.proximos
    + documentAlerts.vencidos + documentAlerts.proximos;
  const metrics = [
    ['Veículos cadastrados', data.total_veiculos, data.veiculos_ativos + ' ativos'],
    ['Motoristas cadastrados', data.total_motoristas, 'Cadastro da operação'],
    ['Custo total da frota', currency.format(data.custo_total_frota), 'Combustível, manutenção e óleo'],
    ['Alertas operacionais', alertCount, 'Quilometragem e vencimentos'],
  ];
  const ranking = data.ranking_custos.filter((row) => row.custo_total > 0).slice(0, 8);
  const maximum = Math.max(1, ...ranking.map((row) => row.custo_total));
  content.append(node('div', { className: 'metrics' }, metrics.map(([label, value, detail]) =>
    node('article', { className: 'panel metric' }, node('span', { textContent: label }),
      node('strong', { textContent: String(value) }), node('small', { textContent: detail })))),
    node('div', { className: 'dashboard-grid' },
      node('article', { className: 'panel' }, heading('Custos por veículo'),
        ranking.length ? ranking.map((row) => node('div', { className: 'rank' },
          node('strong', { textContent: row.placa }),
          node('meter', { value: row.custo_total, max: maximum, ariaLabel: 'Custo de ' + row.placa }),
          currency.format(row.custo_total))) : feedback('Os custos aparecerão após os primeiros registros.')),
      node('article', { className: 'panel' }, heading('Central de alertas'),
        [['Manutenções', data.alertas_manutencao, 'manutencoes'],
          ['Trocas de óleo', data.alertas_troca_oleo, 'trocas-oleo'],
          ['Documentação', documentAlerts, 'documentos']].map(([label, alerts, key]) =>
          node('div', { className: 'alert-row' }, button(label, () => { current = key; showShell(); }),
            node('span', { textContent: alerts.vencidos + ' vencidos · ' + alerts.proximos + ' próximos' }))))));
}

function showModule(content, key, config, data, vehicles, writable) {
  const tableArea = node('div', { className: 'table-area' });
  const actions = node('div', { className: 'actions' });
  const search = node('input', { type: 'search', placeholder: 'Pesquisar registros', ariaLabel: 'Pesquisar registros' });
  const sorting = node('select', { ariaLabel: 'Ordenar registros' },
    node('option', { value: '', textContent: 'Ordem de cadastro (mais recentes)' }),
    config.columns.map((column) => node('option', { value: column, textContent: 'Ordenar por ' + labels[column] })));
  const mappedVehicles = new Map(vehicles.map((v) => [v.id, v.placa]));
  const valueOf = (row, column) => column === 'veiculo_id'
    ? mappedVehicles.get(row[column]) ?? row[column] : row[column];
  let page = 0;
  function renderTable() {
    const query = search.value.trim().toLocaleLowerCase('pt-BR');
    const rows = data.filter((row) => config.columns.some((column) =>
      format(column, valueOf(row, column)).toLocaleLowerCase('pt-BR').includes(query)));
    const sort = sorting.value;
    if (sort) rows.sort((a, b) => {
      const left = valueOf(a, sort);
      const right = valueOf(b, sort);
      return typeof left === 'number' && typeof right === 'number' ? left - right
        : String(left ?? '').localeCompare(String(right ?? ''), 'pt-BR');
    });
    else rows.sort((a, b) => b.id - a.id);
    const total = Math.max(1, Math.ceil(rows.length / 10));
    page = Math.min(page, total - 1);
    const canToggle = writable && config.toggle && session.perfil !== 'operador';
    const head = config.columns.map((column) => node('th', { scope: 'col', textContent: labels[column] }));
    if (canToggle) head.push(node('th', { scope: 'col', textContent: 'Ações' }));
    const body = rows.slice(page * 10, page * 10 + 10).map((row) => {
      const cells = config.columns.map((column) => node('td', { textContent: format(column, valueOf(row, column)) }));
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
      ? node('table', {}, node('thead', {}, node('tr', {}, head)), node('tbody', {}, body))
      : feedback(query ? 'Nenhum registro corresponde à pesquisa.' : 'Nenhum registro cadastrado.'));
    if (total > 1) {
      const previous = button('Anterior', () => { page--; renderTable(); });
      previous.disabled = page === 0;
      const next = button('Próxima', () => { page++; renderTable(); });
      next.disabled = page === total - 1;
      tableArea.append(node('div', { className: 'pagination' }, previous, (page + 1) + ' / ' + total, next));
    }
  }
  search.oninput = sorting.onchange = () => { page = 0; renderTable(); };
  actions.append(search, sorting);
  if (writable) {
    config.actions.forEach((action) => actions.append(button(action[0],
      () => showEditor(content, key, action, vehicles), 'primary')));
  }
  content.append(node('article', { className: 'panel' }, actions, tableArea));
  renderTable();
}

async function showEditor(content, key, [title, path, method, fields], vehicles) {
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
    form.onsubmit = async (event) => {
      event.preventDefault();
      submit.disabled = true;
      const data = Object.fromEntries(new FormData(form));
      fields.forEach(([field, , kind, optional]) => {
        if (optional && !data[field]) delete data[field];
        else if (kind === 'number') data[field] = Number(data[field]);
      });
      if (data.combustiveis) data.combustiveis = [data.combustiveis];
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
  const login = root.querySelector('.login .panel');
  if (demo && login) login.querySelector('h1').after(feedback('Ambiente demonstrativo · dados sintéticos'));
}).catch(() => {});
