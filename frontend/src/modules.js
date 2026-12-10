export const fuels = ['Gasolina', 'Etanol', 'DIESEL S10', 'DIESEL S500'];
const plate = ['placa', 'Placa', 'plate'];
const km = ['km', 'Quilometragem', 'number'];
const date = ['data', 'Data', 'date'];
const cost = ['valor', 'Valor (R$)', 'number'];

const inspection = ['Regular', 'Irregular'];

export const modules = {

  veiculos: {
    title: 'Veículos', icon: '▤', columns: ['placa', 'marca', 'modelo', 'km', 'ativo'],
    actions: [['Cadastrar veículo', '/', 'POST', [
      ['placa', 'Placa'], ['marca', 'Marca'], ['modelo', 'Modelo'], km,
      ['combustiveis', 'Combustíveis permitidos', 'fuel-list'],
    ]]],
    toggle: 'placa',
  },
  motoristas: {
    title: 'Motoristas', icon: '◎', columns: ['nome', 'categoria_cnh', 'ativo'],
    actions: [['Cadastrar motorista', '/', 'POST', [
      ['nome', 'Nome'], ['cpf', 'CPF'], ['cnh', 'CNH'],
      ['categoria_cnh', 'Categoria da CNH', ['A', 'B', 'AB', 'C', 'D', 'E', 'AC', 'AD', 'AE']],
    ]]],
    toggle: 'cpf',
  },
  abastecimentos: {
    title: 'Abastecimentos', icon: '◈', columns: ['veiculo_id', 'data', 'combustivel', 'km', 'quantidade_litro', 'valor_total'],
    actions: [['Registrar abastecimento', '/', 'POST', [
      plate, date, km, ['combustivel', 'Combustível', fuels],
      ['valor_litro', 'Valor por litro (R$)', 'number'], ['quantidade_litro', 'Litros', 'number'],
    ]]],
  },
  'diario-bordo': {
    title: 'Diário de bordo', icon: '↗', columns: ['veiculo_id', 'data', 'hora_saida', 'hora_chegada', 'km_saida', 'km_chegada'],
    actions: [
      ['Registrar saída', '/saida', 'POST', [plate, ['cpf', 'Motorista', 'driver'], date, ['hora_saida', 'Hora de saída', 'time'], ['km_saida', 'KM de saída', 'number']]],
      ['Registrar retorno', '/chegada', 'PATCH', [plate, ['hora_chegada', 'Hora de chegada', 'time'], ['km_chegada', 'KM de chegada', 'number']]],
    ],
  },
  manutencoes: {
    title: 'Manutenções', icon: '◇', columns: ['veiculo_id', 'data', 'tipo', 'descricao', 'km', 'valor'],
    actions: [['Registrar manutenção', '/', 'POST', [
      plate, date, ['tipo', 'Tipo', ['Preventiva', 'Corretiva']], ['descricao', 'Descrição'],
      km, cost, ['proximo_km', 'Próxima manutenção (km)', 'number', true],
    ]]],
  },
  'trocas-oleo': {
    title: 'Trocas de óleo', icon: '◉', columns: ['veiculo_id', 'data', 'tipo_oleo', 'km', 'proxima_troca_km', 'valor'],
    actions: [['Registrar troca de óleo', '/', 'POST', [
      plate, date, km, ['tipo_oleo', 'Tipo de óleo'], ['proxima_troca_km', 'Próxima troca (km)', 'number'], cost,
    ]]],
  },
  documentos: {
    title: 'Documentação', icon: '▧', columns: ['veiculo_id', 'tipo', 'referencia', 'vencimento', 'situacao'],
    actions: [['Cadastrar documento', '/', 'POST', [
      plate, ['tipo', 'Tipo', ['Licenciamento', 'Seguro', 'Outro']],
      ['referencia', 'Referência'], ['vencimento', 'Vencimento', 'date'],
    ]]],
  },
  checklists: {
    title: 'Checklists', icon: '✓',
    columns: ['veiculo_id', 'data', 'etapa', 'pneus', 'freios', 'iluminacao', 'oleo', 'equipamentos', 'observacoes'],
    actions: [['Registrar inspeção', '/', 'POST', [
      plate, date, ['etapa', 'Etapa', ['Antes da viagem', 'Depois da viagem']],
      ['pneus', 'Pneus', inspection], ['freios', 'Freios', inspection], ['iluminacao', 'Iluminação', inspection],
      ['oleo', 'Nível de óleo', inspection], ['equipamentos', 'Equipamentos obrigatórios', inspection],
      ['observacoes', 'Avarias e observações', 'text', true],
    ]]],
  },
};

export const labels = {
  referencia: 'Referência', vencimento: 'Vencimento', situacao: 'Situação', etapa: 'Etapa', pneus: 'Pneus',
  freios: 'Freios', iluminacao: 'Iluminação', oleo: 'Nível de óleo', equipamentos: 'Equipamentos',
  observacoes: 'Observações', veiculo_id: 'Veículo', placa: 'Placa', marca: 'Marca', modelo: 'Modelo', km: 'Quilometragem',
  ativo: 'Situação', nome: 'Nome', categoria_cnh: 'Categoria CNH', data: 'Data',
  combustivel: 'Combustível', quantidade_litro: 'Litros', valor_total: 'Custo',
  hora_saida: 'Saída', hora_chegada: 'Retorno', km_saida: 'KM inicial', km_chegada: 'KM final',
  tipo: 'Tipo', descricao: 'Descrição', valor: 'Custo', tipo_oleo: 'Óleo', proxima_troca_km: 'Próxima troca (km)',
};
