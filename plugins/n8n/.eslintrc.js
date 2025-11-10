module.exports = {
  parser: '@typescript-eslint/parser',
  parserOptions: {
    ecmaVersion: 2020,
    sourceType: 'module',
  },
  extends: [
    'plugin:n8n-nodes-base/nodes',
  ],
  rules: {
    'n8n-nodes-base/node-class-description-name-miscased': 'warn',
    'n8n-nodes-base/node-param-default-wrong-for-options': 'warn',
    'n8n-nodes-base/node-param-description-missing-final-period': 'warn',
    'n8n-nodes-base/node-param-display-name-miscased': 'warn',
  },
};
