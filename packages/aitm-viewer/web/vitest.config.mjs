import {defineConfig} from 'vitest/config';
export default defineConfig({
  test: {
    include: ['tests/*.mjs','tests/**/*.test.mjs'],
    environment: 'jsdom',
    coverage: {
      provider: 'v8',
      include: ['src/**/*.ts'],
      reporter: ['text','json-summary'],
      thresholds: {lines: 90}
    }
  }
});
