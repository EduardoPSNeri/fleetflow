export async function apiRequest(endpoint, { token, data, method = 'GET' } = {}) {
  const headers = {};
  if (token) headers.Authorization = 'Bearer ' + token;
  if (data) headers['Content-Type'] = 'application/json';
  const response = await fetch(endpoint, {
    method, headers, body: data ? JSON.stringify(data) : undefined,
  });
  if (response.status === 204) return null;
  const payload = await response.json();
  if (!response.ok) {
    const message = Array.isArray(payload.detail)
      ? payload.detail.map((item) => item.loc.at(-1) + ': ' + item.msg).join(' · ')
      : payload.detail;
    throw Object.assign(new Error(message || 'Falha na comunicação com a API.'), {
      status: response.status,
    });
  }
  return payload;
}
