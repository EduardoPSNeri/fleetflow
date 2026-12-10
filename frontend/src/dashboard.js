import { alertGroups } from './shell.js';
import { control, currency, feedback, heading, icon, node } from './ui.js';

const categories = ['Combustível', 'Manutenção', 'Troca de óleo'];
const formatter = new Intl.DateTimeFormat('pt-BR', { month: 'short' });
const sum = (records) => records.reduce((total, row) => total + row.valor, 0);

export function costChart(records, months) {
  const model = months.map(({ key, label }) => ({
    label, values: categories.map((category) => sum(records.filter((entry) => entry.data.slice(0, 7) === key && entry.categoria === category))),
  }));
  if (!records.length) return feedback('Registre despesas ou selecione outro período para ver a evolução.');
  const maximum = Math.max(1, ...model.map(({ values }) => values.reduce((a, b) => a + b, 0)));
  return node('div', { className: 'cost-chart' },
    node('div', { className: 'chart-axis', ariaHidden: 'true' },
      [1, .75, .5, .25, 0].map((fraction) => node('span', { textContent: new Intl.NumberFormat('pt-BR', {
        notation: 'compact', maximumFractionDigits: 1,
      }).format(maximum * fraction) }))),
    node('div', { className: 'chart-columns' }, model.map(({ label, values }) => {
      const total = values.reduce((a, b) => a + b, 0);
      const description = label + ' · ' + currency.format(total) + ' · ' +
        values.map((value, i) => categories[i] + ' ' + currency.format(value)).join(' · ');
      const bar = node('div', { className: 'bar-stack', tabIndex: 0, title: description, ariaLabel: description },
        values.map((value, i) => {
          const segment = node('span', { className: 'bar-segment series-' + i });
          segment.style.height = 100 * value / maximum + '%';
          return segment;
        }), node('span', { className: 'chart-tip', textContent: description }));
      return node('div', { className: 'chart-column' }, bar, node('span', { textContent: label }));
    })));
}

function monthRange(count) {
  const today = new Date();
  return Array.from({ length: count }, (_, index) => {
    const day = new Date(today.getFullYear(), today.getMonth() - count + index + 1, 1);
    return { key: day.getFullYear() + '-' + String(day.getMonth() + 1).padStart(2, '0'), label: formatter.format(day).replace('.', '') };
  });
}

export function renderDashboard(content, { data, docs, trips, costs, vehicles, navigate, action }) {
  const groups = alertGroups(data, docs);
  const openTrips = new Set(trips.filter((trip) => !trip.hora_chegada).map((trip) => trip.veiculo_id));
  const inUse = openTrips.size;
  const available = vehicles.filter((vehicle) => vehicle.ativo && !openTrips.has(vehicle.id)).length;
  const alertCount = groups.reduce((count, [, , , alert]) => count + alert.vencidos + alert.proximos, 0);
  const quick = node('div', { className: 'hero-actions' },
    action ? control('Registrar saída', 'Plus', () => action('diario-bordo'), 'hero-primary') : null,
    control('Analisar custos', 'ArrowUpRight', () => navigate('custos'), 'hero-secondary'));
  const hero = node('section', { className: 'dashboard-hero' }, node('div', { className: 'hero-copy' },
    node('p', { className: 'eyebrow', textContent: 'CENTRAL DE OPERAÇÕES' }),
    node('h1', { textContent: 'Visão geral da frota' }),
    node('p', { textContent: 'Acompanhe a operação, os custos e os próximos vencimentos.' }), quick),
    node('div', { className: 'hero-track', ariaHidden: 'true' }, icon('Route', 180)));
  const metrics = [
    ['Veículos cadastrados', data.total_veiculos, available + ' disponíveis · ' + data.veiculos_inativos + ' inativos', 'Truck'],
    ['Veículos em viagem', inUse, 'Com saída e retorno pendente', 'Route'],
    ['Motoristas cadastrados', data.total_motoristas, 'Cadastros da operação', 'UsersRound'],
    ['Alertas operacionais', alertCount, 'Vencidos ou próximos do prazo', 'CircleAlert'],
  ];
  const kpis = node('div', { className: 'metrics' }, metrics.map(([label, value, detail, glyph], index) =>
    node('article', { className: 'panel metric' }, node('span', { className: 'metric-icon tone-' + index }, icon(glyph)),
      node('span', { className: 'metric-label', textContent: label }),
      node('strong', { textContent: String(value) }), node('small', { textContent: detail }))));
  const period = node('select', { ariaLabel: 'Período dos custos' }, [3, 6, 12].map((count) =>
    node('option', { value: String(count), textContent: 'Últimos ' + count + ' meses' })));
  period.value = '6';
  const report = node('div');
  const chart = node('article', { className: 'panel chart-panel' },
    node('div', { className: 'panel-header' }, heading('Evolução de custos'), period), report);
  const closedMonths = monthRange(3).slice(0, 2);
  const closedCosts = closedMonths.map(({ key }) => costs.filter((row) => row.data.startsWith(key)));
  const comparison = closedCosts.every((group) => group.length > 0) && sum(closedCosts[0]) > 0
    ? node('p', { className: 'comparison', textContent: new Intl.NumberFormat('pt-BR', {
      style: 'percent', signDisplay: 'exceptZero', maximumFractionDigits: 1,
    }).format(sum(closedCosts[1]) / sum(closedCosts[0]) - 1) + ' em ' + closedMonths[1].label + ' vs. ' +
      closedMonths[0].label + ' · meses completos' }) : null;
  function renderCosts() {
    const months = monthRange(Number(period.value));
    const items = costs.filter((row) => row.data >= months[0].key && row.data.slice(0, 7) <= months.at(-1).key);
    report.replaceChildren(node('strong', { className: 'chart-value', textContent: currency.format(sum(items)) }),
      node('p', { className: 'muted chart-caption', textContent: 'Despesas registradas no período' }),
      comparison, costChart(items, months),
      node('div', { className: 'chart-legend' }, categories.map((name, i) =>
        node('span', {}, node('i', { className: 'series-' + i }), name))));
  }
  period.onchange = renderCosts;
  renderCosts();
  const alertPanel = node('article', { className: 'panel alerts-panel' }, heading('Central de alertas'),
    node('p', { className: 'muted', textContent: 'Vencimentos e limites de quilometragem' }),
    groups.map(([label, key, glyph, numbers]) => node('div', { className: 'alert-item' },
      node('span', { className: 'metric-icon tone-3' }, icon(glyph)),
      node('div', {}, node('strong', { textContent: label }), node('small', { textContent:
        numbers.vencidos + ' vencidos · ' + numbers.proximos + ' próximos' })),
      control('Ver ' + label.toLowerCase(), 'ChevronRight', () => navigate(key), 'quiet', true))));
  const ranking = data.ranking_custos.filter((row) => row.custo_total > 0).slice(0, 5);
  const top = Math.max(1, ...ranking.map((row) => row.custo_total));
  const rankingPanel = node('article', { className: 'panel' }, heading('Custos por veículo'), ranking.length ?
    ranking.map((row) => node('div', { className: 'rank' }, node('strong', { textContent: row.placa }),
      node('meter', { value: row.custo_total, max: top, ariaLabel: 'Custo de ' + row.placa }), currency.format(row.custo_total))) :
    feedback('O ranking aparece quando houver despesas registradas.'));
  const activity = node('article', { className: 'panel' }, heading('Despesas recentes'),
    costs.length ? costs.slice(0, 5).map((row) => node('div', { className: 'activity-row' },
      node('span', { className: 'metric-icon tone-0' }, icon('Wallet', 16)),
      node('div', {}, node('strong', { textContent: row.categoria }), node('small', { textContent: row.placa + ' · ' + row.data.split('-').reverse().join('/') })),
      node('strong', { textContent: currency.format(row.valor) }))) : feedback('Nenhuma despesa cadastrada.'));
  content.replaceChildren(hero, kpis, node('div', { className: 'dashboard-grid executive-grid' }, chart, alertPanel, rankingPanel, activity));
  return groups;
}
