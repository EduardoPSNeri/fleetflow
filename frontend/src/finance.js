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
      const months = new Map();
      for (const item of records) {
        const month = item.data.slice(0, 7);
        months.set(month, (months.get(month) ?? 0) + item.valor);
      }
      const total = records.reduce((sum, item) => sum + item.valor, 0);
      const maximum = Math.max(1, ...months.values());
      output.replaceChildren(node('h2', { textContent: 'Total no período · ' + currency.format(total) }),
        [...months].map(([month, value]) => node('div', { className: 'rank' },
          node('strong', { textContent: month.split('-').reverse().join('/') }),
          node('meter', { value, max: maximum, ariaLabel: 'Custo mensal de ' + month }),
          currency.format(value))),
        feedback(records.length + ' lançamentos · Baixe o CSV para consultar os detalhes.'));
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
