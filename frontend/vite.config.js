import { defineConfig } from 'vite';
import { fileURLToPath } from 'node:url';

export default defineConfig({
  build: {
    rolldownOptions: {
      input: {
        app: fileURLToPath(new URL('./index.html', import.meta.url)),
        presentation: fileURLToPath(new URL('./apresentacao.html', import.meta.url)),
      },
    },
  },
  server: {
    proxy: Object.fromEntries(
      ['auth', 'health', 'dashboard', 'veiculos', 'motoristas', 'abastecimentos',
        'diario-bordo', 'manutencoes', 'trocas-oleo', 'documentos', 'checklists', 'custos', 'administracao'].map((prefix) => [
        '/' + prefix, 'http://127.0.0.1:8000',
      ]),
    ),
  },
});
