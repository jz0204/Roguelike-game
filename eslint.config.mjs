import js from '@eslint/js';
const browser = [
  'AudioContext',
  'Event',
  'Image',
  'performance',
  'console',
  'navigator',
  'localStorage',
  'window',
  'document',
  'matchMedia',
  'devicePixelRatio',
  'screen',
  'location',
  'fetch',
  'requestAnimationFrame',
  'structuredClone',
  'setTimeout',
  'clearTimeout',
];
const node = [
  'process',
  'atob',
  'URL',
  'Blob',
  'Buffer',
  'global',
  'console',
  'performance',
  'setTimeout',
  'clearTimeout',
  'structuredClone',
  'document',
];
const globals = (names) => Object.fromEntries(names.map((name) => [name, 'readonly']));
export default [
  { ignores: ['dist/', 'node_modules/'] },
  js.configs.recommended,
  { files: ['src/*.js'], languageOptions: { globals: globals(browser) } },
  { files: ['**/*.mjs'], languageOptions: { globals: globals(node) } },
  {
    rules: {
      'no-unused-vars': [
        'error',
        { args: 'after-used', argsIgnorePattern: '^_', ignoreRestSiblings: true },
      ],
    },
  },
];
