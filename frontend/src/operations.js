import { currency, feedback, heading, icon, node, statusBadge } from './ui.js';

const number = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 1 });
const total = (rows, key) => rows.reduce((sum, row) => sum + (row[key] ?? 0), 0);

export function operationalSummary(key, rows, request) {
  let stats;
  if (key === 'abastecimentos') stats = [
    ['Lançamentos', rows.length, 'Fuel'],
    ['Volume registrado', number.format(total(rows, 'quantidade_litro')) + ' L', 'Droplet'],
    ['Despesas registradas', currency.format(total(rows, 'valor_total')), 'Wallet'],
  ];
  if (key === 'documentos') stats = ['Vigente', 'Próximo', 'Vencido'].map((status) =>
    [status === 'Vigente' ? 'Vigentes' : status === 'Próximo' ? 'Próximos do vencimento' : 'Vencidos',
      rows.filter((row) => row.situacao === status).length, status === 'Vigente' ? 'FileCheck2' : 'CircleAlert']);
  if (key === 'checklists') {
    const irregular = rows.filter((row) => ['pneus', 'freios', 'iluminacao', 'oleo', 'equipamentos']
      .some((field) => row[field] === 'Irregular')).length;
    stats = [['Inspeções registradas', rows.length, 'ClipboardCheck'],
      ['Com irregularidade', irregular, 'CircleAlert']];
  }
  if (['manutencoes', 'trocas-oleo'].includes(key)) {
    const target = node('section', { className: 'panel operations-summary' }, heading('Prioridades por quilometragem'),
      feedback('Consultando a próxima revisão…'));
    request('/' + key + '/alertas').then((alerts) => {
      const priority = alerts.filter((alert) => alert.status !== 'OK').sort((a, b) => a.km_restantes - b.km_restantes);
      target.replaceChildren(heading('Prioridades por quilometragem'),
        priority.length ? node('div', { className: 'maintenance-queue' }, priority.slice(0, 4).map((item) =>
          node('div', { className: 'trip-row' }, icon('Gauge'), node('strong', { textContent: item.placa }),
            statusBadge(item.status === 'Vencida' ? 'Vencido' : item.status),
            item.km_restantes != null ? node('span', {
              textContent: item.km_restantes < 0 ? number.format(-item.km_restantes) + ' km acima do limite'
                : number.format(item.km_restantes) + ' km até o limite',
            }) : null))) : feedback('Não há alertas por quilometragem.'));
    }).catch((error) => target.replaceChildren(heading('Prioridades por quilometragem'), feedback(error.message, true)));
    return target;
  }
  if (!stats) return null;
  return node('section', { className: 'operations-kpis', ariaLabel: 'Resumo do módulo' },
    stats.map(([label, value, glyph]) => node('article', { className: 'panel operation-kpi' },
      node('span', { className: 'metric-icon tone-0' }, icon(glyph)), node('div', {},
        node('div', { className: 'muted', textContent: label }), node('strong', { textContent: String(value) })))));
}
