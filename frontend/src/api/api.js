export async function apiRequest(endpoint, { token, data, method = 'GET' } = {}) {
  const headers = { Accept: 'application/json' };
  if (token) headers.Authorization = 'Bearer ' + token;
  if (data !== undefined) headers['Content-Type'] = 'application/json';

  let response;
  try {
    response = await fetch(endpoint, {
      method, headers, body: data === undefined ? undefined : JSON.stringify(data),
    });
  } catch (cause) {
    throw new Error('Não foi possível conectar ao FleetFlow. Verifique a conexão e tente novamente.', { cause });
  }
  if (response.status === 204) return null;

  const payload = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = payload?.detail;
    const message = Array.isArray(detail)
      ? detail.map((item) => [item.loc?.at(-1), item.msg].filter(Boolean).join(': ')).join(' · ')
      : typeof detail === 'string' ? detail : null;
    throw Object.assign(new Error(message || 'A operação falhou. Tente novamente.'), {
      status: response.status,
    });
  }
  if (payload === null) throw new Error('O FleetFlow recebeu uma resposta inválida do servidor.');
  return payload;
}
