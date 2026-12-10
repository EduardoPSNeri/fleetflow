import { button, feedback, heading, node, statusBadge } from './ui.js';

export function showAdmin(content, { formField, request, login }) {
  const result = node('div', { className: 'table-area' });
  const status = node('div');
  const submit = node('button', { type: 'submit', className: 'primary', textContent: 'Criar conta' });
  const form = node('form', {},
    formField(['login', 'Usuário']),
    formField(['senha', 'Senha inicial', 'password']),
    formField(['perfil', 'Perfil', ['administrador', 'gestor', 'operador', 'motorista', 'visualizador']]),
    submit, status);
  form.elements.senha.minLength = 6;
  form.elements.senha.maxLength = 128;
  form.elements.senha.autocomplete = 'new-password';
  form.elements.login.maxLength = 100;
  let query = 0;
  async function showTable(kind, offset = 0) {
    const revision = ++query;
    result.replaceChildren(feedback('Carregando informações…'));
    const columns = kind === 'usuarios'
      ? [['login', 'Usuário'], ['perfil', 'Perfil'], ['ativo', 'Situação'], ['acao', 'Ações']]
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
        const cells = columns.map(([key, label]) => {
          const cell = node('td');
          cell.dataset.label = label;
          if (key === 'ativo') {
            cell.append(statusBadge(row.ativo ? 'Ativo' : 'Inativo'));
            return cell;
          }
          if (key === 'acao') {
            if (row.login === login) {
              cell.textContent = 'Sua conta';
              return cell;
            }
            const toggle = button(row.ativo ? 'Inativar' : 'Reativar', async () => {
              if (row.ativo && !window.confirm('Inativar a conta e encerrar as sessões de ' + row.login + '?')) return;
              toggle.disabled = true;
              try {
                await request('/administracao/usuarios/' + row.id + '/status', {
                  method: 'PATCH', data: { ativo: !row.ativo },
                });
                if (revision === query) await showTable(kind, offset);
              } catch (error) {
                if (revision === query) result.prepend(feedback(error.message, true));
              } finally {
                toggle.disabled = false;
              }
            });
            cell.append(toggle);
            return cell;
          }
          const value = key === 'instante' ? new Date(row[key] * 1000).toLocaleString('pt-BR') : row[key];
          cell.textContent = String(value);
          return cell;
        });
        return node('tr', {}, cells);
      });
      result.replaceChildren(heading(kind === 'usuarios' ? 'Usuários' : 'Auditoria'),
        rows.length ? node('table', { className: 'responsive-table' }, node('thead', {}, node('tr', {}, headers)), node('tbody', {}, visibleRows))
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
