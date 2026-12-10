import { button, feedback, heading, node, statusBadge } from './ui.js';

export async function showDriver(content, driver, request, back, edit) {
  if (!driver) { content.replaceChildren(feedback('Motorista não encontrado.', true), button('Voltar', back)); return; }
  const history = node('section', { className: 'panel' }, heading('Histórico de viagens'), feedback('Consultando viagens…'));
  content.replaceChildren(button('Voltar para motoristas', back, 'quiet'),
    node('article', { className: 'dashboard-hero vehicle-hero' }, node('div', {},
      node('h2', { textContent: driver.nome }),
      node('p', { textContent: 'Categoria da CNH · ' + driver.categoria_cnh })),
      statusBadge(driver.ativo ? 'Ativo' : 'Inativo')),
    node('section', { className: 'panel driver-data' }, heading('Cadastro do motorista'),
      node('p', { textContent: 'CPF · ' + driver.cpf }), node('p', { textContent: 'CNH · ' + driver.cnh }),
      edit ? button('Editar cadastro', edit, 'primary') : null), history);
  try {
    const [trips, vehicles] = await Promise.all([request('/diario-bordo/'), request('/veiculos/')]);
    const plates = new Map(vehicles.map((vehicle) => [vehicle.id, vehicle.placa]));
    const rows = trips.filter((trip) => trip.motorista_id === driver.id).sort((a, b) => b.id - a.id);
    history.replaceChildren(heading('Histórico de viagens'), rows.length ?
      node('ol', { className: 'timeline' }, rows.map((row) => node('li', {},
        node('time', { textContent: row.data.split('-').reverse().join('/') }),
        node('strong', { textContent: plates.get(row.veiculo_id) ?? String(row.veiculo_id) }),
        statusBadge(row.hora_chegada ? 'Concluída' : 'Em andamento'))))
      : feedback('Nenhuma viagem registrada para este motorista.'));
  } catch (error) {
    history.replaceChildren(heading('Histórico de viagens'), feedback(error.message, true));
  }
}
