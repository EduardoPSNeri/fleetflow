import { brand, button, control, icon, modal, node, feedback, heading } from './ui.js';

const sections = [
  ['Visão gerencial', [['dashboard', 'Visão geral', 'LayoutDashboard']]],
  ['Operações', [['veiculos', 'Veículos', 'Truck'], ['motoristas', 'Motoristas', 'UsersRound'],
    ['diario-bordo', 'Diário de bordo', 'Route'], ['abastecimentos', 'Abastecimentos', 'Fuel']]],
  ['Gestão de ativos', [['manutencoes', 'Manutenções', 'Wrench'], ['trocas-oleo', 'Trocas de óleo', 'Droplet'],
    ['documentos', 'Documentação', 'FileCheck2'], ['checklists', 'Checklists', 'ClipboardCheck']]],
  ['Inteligência', [['custos', 'Custos e relatórios', 'ChartNoAxesCombined']]],
  ['Administração', [['administracao', 'Administração', 'Settings2']]],
];
let closeKeyboardListener;
let collapsed = false;

export function alertGroups(data, docs) {
  return [
    ['Manutenções', 'manutencoes', 'Wrench', data.alertas_manutencao],
    ['Trocas de óleo', 'trocas-oleo', 'Droplet', data.alertas_troca_oleo],
    ['Documentação', 'documentos', 'FileCheck2', {
      vencidos: docs.filter((doc) => doc.situacao === 'Vencido').length,
      proximos: docs.filter((doc) => doc.situacao === 'Próximo').length,
    }],
  ];
}

const alertTotal = (alerts) => alerts.vencidos + alerts.proximos;

function alertDialog(request, navigate) {
  const dialog = modal('Notificações');
  const content = node('div', {}, feedback('Consultando alertas…'));
  dialog.append(heading('Notificações'),
    content, button('Fechar', () => dialog.close()));
  dialog.showModal();
  Promise.all([request('/dashboard/'), request('/documentos/')]).then(([data, docs]) => {
    const groups = alertGroups(data, docs).filter(([, , , alerts]) => alertTotal(alerts));
    content.replaceChildren(...(groups.length ? groups.map(([label, key, glyph, alerts]) =>
      control(label + ' · ' + alertTotal(alerts), glyph, () => { dialog.close(); navigate(key); }, 'quiet'))
      : [feedback('Nenhum alerta de vencimento ou quilometragem.')]));
  }).catch((error) => content.replaceChildren(feedback(error.message, true)));
}

function openCommands(pages, navigate, action) {
  const dialog = modal('Buscar no FleetFlow', 'command');
  const input = node('input', { type: 'search', placeholder: 'Buscar módulo ou ação…', ariaLabel: 'Buscar módulo ou ação' });
  const results = node('div', { className: 'command-results' });
  const commands = pages.map(([key, label, glyph]) => [label, glyph, () => navigate(key)]);
  for (const [key, title, glyph] of [['veiculos', 'Cadastrar veículo', 'Plus'], ['diario-bordo', 'Registrar saída', 'Route'],
    ['abastecimentos', 'Registrar abastecimento', 'Fuel']]) {
    if (action && pages.some(([page]) => page === key)) commands.push([title, glyph, () => action(key)]);
  }
  const render = () => {
    const query = input.value.toLocaleLowerCase('pt-BR').normalize('NFD').replace(/\p{M}/gu, '');
    const matches = commands.filter(([label]) => label.toLocaleLowerCase('pt-BR').normalize('NFD').replace(/\p{M}/gu, '').includes(query));
    results.replaceChildren(...(matches.length ? matches.map(([label, glyph, activate]) =>
      control(label, glyph, () => { dialog.close(); activate(); }, 'quiet')) : [feedback('Nenhum resultado.')]));
  };
  input.oninput = render;
  input.onkeydown = (event) => {
    if (event.key === 'ArrowDown') { event.preventDefault(); results.querySelector('button')?.focus(); }
    if (event.key === 'Enter') { event.preventDefault(); results.querySelector('button')?.click(); }
  };
  dialog.append(input, results);
  render();
  dialog.showModal();
  input.focus();
}

export function clearShellKeyboard() {
  if (closeKeyboardListener) document.removeEventListener('keydown', closeKeyboardListener);
}

export function shell({ session, current, demo, request, navigate, action, logout }) {
  clearShellKeyboard();
  const { perfil, login } = session;
  const groups = perfil === 'motorista' ? [['Perfil', [['perfil', 'Minha conta', 'UsersRound']]]] :
    sections.map(([label, links]) => [label, links.filter(([key]) =>
      (key !== 'administracao' || perfil === 'administrador') && (key !== 'motoristas' || perfil !== 'visualizador'))])
      .filter(([, links]) => links.length);
  const pages = groups.flatMap(([, links]) => links);
  const caption = pages.find(([key]) => key === current)?.[1] ?? 'Visão geral';
  const main = node('main', { id: 'content' });
  const side = node('aside', { className: 'sidebar' }, brand());
  const nav = node('nav', { ariaLabel: 'Módulos' });
  const links = new Map();
  for (const [label, list] of groups) {
    const section = node('div', { className: 'nav-group' }, node('p', { textContent: label }));
    for (const [key, text, glyph] of list) {
      const link = control(text, glyph, () => navigate(key), 'nav-item');
      link.title = text;
      link.setAttribute('aria-label', text);
      link.replaceChildren(icon(glyph), node('span', { className: 'nav-label', textContent: text }));
      if (key === current) link.setAttribute('aria-current', 'page');
      section.append(link);
      links.set(key, link);
    }
    nav.append(section);
  }
  const identity = node('div', { className: 'identity' }, node('span', { className: 'avatar', textContent: login.slice(0, 2).toUpperCase() }),
    node('div', { className: 'identity-copy' }, node('strong', { textContent: login }), node('small', { textContent: perfil })));
  side.append(nav, identity);
  const drawer = node('dialog', { className: 'mobile-drawer', ariaLabel: 'Menu de módulos' });
  drawer.append(control('Fechar menu', 'X', () => drawer.close(), 'quiet'));
  drawer.addEventListener('close', () => side.insertBefore(nav, identity));
  const toggle = control('Menu', 'PanelLeft', () => {
    if (matchMedia('(max-width: 760px)').matches) {
      drawer.append(nav);
      drawer.showModal();
    } else {
      collapsed = !collapsed;
      layout.classList.toggle('collapsed', collapsed);
      toggle.setAttribute('aria-expanded', String(!collapsed));
    }
  }, 'quiet', true);
  toggle.setAttribute('aria-expanded', String(!collapsed));
  const theme = control('Tema', 'Moon', () => {
    const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.theme = next;
    localStorage.setItem('fleetflow-theme', next);
    theme.replaceChildren(icon(next === 'dark' ? 'Sun' : 'Moon'));
  }, 'quiet', true);
  if (document.documentElement.dataset.theme === 'dark') theme.replaceChildren(icon('Sun'));
  const search = control('Buscar', 'Search', () => openCommands(pages, navigate, action), 'global-search');
  search.append(node('kbd', { textContent: 'Ctrl K' }));
  closeKeyboardListener = (event) => {
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k' && !document.querySelector('dialog[open]')) {
      event.preventDefault();
      openCommands(pages, navigate, action);
    }
  };
  document.addEventListener('keydown', closeKeyboardListener);
  const bell = perfil !== 'motorista' ? control('Notificações', 'Bell', () => alertDialog(request, navigate), 'quiet', true) : null;
  const top = node('header', { className: 'topbar' },
    node('div', { className: 'top-context' }, toggle, node('span', { textContent: 'FleetFlow' }), icon('ChevronRight', 14),
      node('strong', { textContent: caption })),
    node('div', { className: 'top-actions' }, search, demo ? node('span', { className: 'demo', textContent: 'Ambiente demonstrativo' }) : null,
      bell, theme, control('Sair', 'LogOut', logout, 'quiet', true)));
  const layout = node('div', { className: 'layout' + (collapsed ? ' collapsed' : '') },
    side, node('div', { className: 'workspace' }, top,
      demo ? node('div', { className: 'mobile-environment', textContent: 'Ambiente demonstrativo' }) : null,
      main), drawer);
  return { layout, main, setAlerts(groups) {
    for (const [, key, , alerts] of groups) {
      const link = links.get(key);
      if (link && alertTotal(alerts)) link.append(node('span', { className: 'nav-count', textContent: alertTotal(alerts) }));
    }
    if (bell) bell.classList.toggle('has-alerts', groups.some(([, , , alerts]) => alertTotal(alerts)));
  } };
}
