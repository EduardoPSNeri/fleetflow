import { button, currency, feedback, heading, node, statusBadge } from './ui.js';

const sections = [
  ['Abastecimentos', '/abastecimentos/', (r) => [r.data, r.combustivel, currency.format(r.valor_total)]],
  ['Viagens', '/diario-bordo/', (r) => [r.data, r.hora_saida, r.hora_chegada ? 'Retorno às ' + r.hora_chegada : 'Em andamento']],
  ['Despesas', '/custos/', (r) => [r.data, r.categoria, currency.format(r.valor)]],
  ['Documentos', '/documentos/', (r) => [r.vencimento, r.tipo, r.situacao]],
  ['Manutenções', '/manutencoes/', (r) => [r.data, r.descricao, currency.format(r.valor)]],
  ['Trocas de óleo', '/trocas-oleo/', (r) => [r.data, r.tipo_oleo ?? 'Troca de óleo', currency.format(r.valor)]],
  ['Checklists', '/checklists/', (r) => [r.data, r.etapa, r.observacoes || 'Inspeção registrada']],
];

export async function showVehicle(content, vehicle, request, back, edit) {
  if (!vehicle) {
    content.replaceChildren(feedback('Veículo não encontrado.', true), button('Voltar', back));
    return;
  }
  const body = node('div', { className: 'vehicle-history' });
  const tabs = node('div', { className: 'tab-strip', ariaLabel: 'Histórico do veículo' });
  const cache = new Map();
  let version = 0;
  async function select(index) {
    const revision = ++version;
    const [name, endpoint, rowValues] = sections[index];
    [...tabs.children].forEach((tab, i) => tab.setAttribute('aria-pressed', String(i === index)));
    body.replaceChildren(feedback('Carregando ' + name.toLowerCase() + '…'));
    try {
      const plate = encodeURIComponent(vehicle.placa);
      const path = endpoint === '/custos/' ? endpoint + '?placa=' + plate
        : ['/abastecimentos/', '/manutencoes/', '/trocas-oleo/'].includes(endpoint)
          ? endpoint + plate + '/historico'
          : endpoint + '?veiculo_id=' + vehicle.id;
      const rows = cache.get(endpoint) ?? await request(path);
      cache.set(endpoint, rows);
      if (revision !== version) return;
      const items = rows.map(rowValues).sort(([a], [b]) => String(b).localeCompare(String(a)));
      body.replaceChildren(heading(name),
        items.length ? node('ol', { className: 'timeline' }, items.map(([date, label, value]) =>
          node('li', {}, node('time', { textContent: date?.split('-').reverse().join('/') ?? '—' }),
            node('strong', { textContent: label }), node('span', { textContent: value }))))
          : feedback('Nenhum registro para este veículo.'));
    } catch (error) {
      if (revision === version) body.replaceChildren(feedback(error.message, true), button('Tentar novamente', () => select(index)));
    }
  }
  sections.forEach(([name], index) => tabs.append(button(name, () => select(index), 'tab')));
  content.replaceChildren(button('Voltar para veículos', back, 'quiet'),
    node('article', { className: 'dashboard-hero vehicle-hero' }, node('div', {},
      node('p', { className: 'eyebrow', textContent: vehicle.placa }),
      node('h2', { textContent: vehicle.marca + ' ' + vehicle.modelo }),
      node('p', { textContent: 'Odômetro · ' + Number(vehicle.km).toLocaleString('pt-BR') + ' km' }),
      node('p', { textContent: 'Combustíveis · ' + (vehicle.combustiveis.join(', ') || 'Sem restrição cadastrada') })),
      node('div', { className: 'actions' }, statusBadge(vehicle.ativo ? 'Ativo' : 'Inativo'),
        edit ? button('Editar cadastro', edit, 'hero-secondary') : null)),
    node('section', { className: 'panel' }, tabs, body));
  select(0);
}
