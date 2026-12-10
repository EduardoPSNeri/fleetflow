import { defineConfig } from 'vite';

export default defineConfig({
  server: {
    proxy: Object.fromEntries(
      ['auth', 'health', 'dashboard', 'veiculos', 'motoristas', 'abastecimentos',
        'diario-bordo', 'manutencoes', 'trocas-oleo', 'documentos', 'checklists', 'custos', 'administracao'].map((prefix) => [
        '/' + prefix, 'http://127.0.0.1:8000',
      ]),
    ),
  },
});
