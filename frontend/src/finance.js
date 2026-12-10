import { costChart } from './dashboard.js';

export function showFinance(content, vehicles, request, ui) {
  const { node, button, feedback, formField, currency } = ui;
  const dates = [['inicio', 'De', 'date', true], ['fim', 'Até', 'date', true]];
  const filters = node('form', { className: 'actions' },
    dates.map((field) => formField(field)),
    formField(['placa', 'Veículo', 'plate', true], vehicles),
    formField(['categoria', 'Categoria', ['Combustível', 'Manutenção', 'Troca de óleo'], true]),
    node('button', { type: 'submit', className: 'primary', textContent: 'Filtrar' }));
  const output = node('section');
  const exportButton = button('Exportar CSV', () => {
    const quote = (value) => {
      const text = String(value ?? '');
      const safe = /^[\s]*[=+@-]/.test(text) || /^[\t\r\n]/.test(text) ? "'" + text : text;
      return '"' + safe.replaceAll('"', '""') + '"';
    };
    const csv = [
      'Veículo;Data;Categoria;Valor (R$)',
      ...records.map(({ placa, data, categoria, valor }) =>
        [placa, data, categoria, valor.toFixed(2).replace('.', ',')].map(quote).join(';')),
    ].join('\r\n');
    const url = URL.createObjectURL(new Blob(['\uFEFF', csv], { type: 'text/csv;charset=utf-8' }));
    node('a', { href: url, download: 'fleetflow-custos.csv' }).click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  });
  let records = [];
  const submit = filters.querySelector('[type=submit]');
  filters.append(exportButton);
  content.replaceChildren(node('article', { className: 'panel' }, filters, output));

  async function load(event) {
    event?.preventDefault();
    submit.disabled = exportButton.disabled = true;
    output.replaceChildren(feedback('Consultando despesas…'));
    const params = new URLSearchParams([...new FormData(filters)].filter(([, value]) => value));
    try {
      records = await request('/custos/?' + params);
      if (!records.length) {
        output.replaceChildren(feedback('Nenhuma despesa no período selecionado.'));
        return;
      }
      const months = [...new Set(records.map((item) => item.data.slice(0, 7)))].sort()
        .slice(-12).map((key) => ({ key, label: key.slice(5) + '/' + key.slice(2, 4) }));
      const total = records.reduce((sum, item) => sum + item.valor, 0);
      const categories = [...new Set(records.map((row) => row.categoria))];
      const visible = records.slice(0, 12);
      const table = node('table', { className: 'responsive-table' },
        node('thead', {}, node('tr', {}, ['Veículo', 'Data', 'Categoria', 'Valor'].map((textContent) =>
          node('th', { scope: 'col', textContent })))),
        node('tbody', {}, visible.map((row) => node('tr', {},
          [[row.placa, 'Veículo'], [row.data.split('-').reverse().join('/'), 'Data'], [row.categoria, 'Categoria'],
            [currency.format(row.valor), 'Valor']].map(([textContent, label]) => {
            const cell = node('td', { textContent });
            cell.dataset.label = label;
            return cell;
          })))));
      output.replaceChildren(node('div', { className: 'finance-summary' },
        node('h2', { textContent: 'Total no período · ' + currency.format(total) }),
        node('p', { className: 'muted', textContent: records.length + ' lançamentos' })),
        node('div', { className: 'dashboard-grid' },
          node('section', { className: 'panel' }, node('h2', { textContent: 'Evolução por mês' }),
            costChart(records, months), node('small', { textContent: 'Até 12 meses com lançamentos no filtro.' })),
          node('section', { className: 'panel' }, node('h2', { textContent: 'Totais por categoria' }),
            categories.map((category) => node('div', { className: 'activity-row' },
              node('div', { textContent: category }),
              node('strong', { textContent: currency.format(records.filter((row) => row.categoria === category)
                .reduce((sum, row) => sum + row.valor, 0)) }))))),
        node('div', { className: 'table-area' }, node('h2', { textContent: 'Despesas recentes' }), table),
        feedback('O CSV inclui todos os lançamentos do filtro.'));
      exportButton.disabled = false;
    } catch (error) {
      output.replaceChildren(feedback(error.message, true));
    } finally {
      submit.disabled = false;
    }
  }

  filters.onsubmit = load;
  load();
}
