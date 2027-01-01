// ESLint 9 flat config — remplace .eslintrc.json et .eslintignore (2027-01-01).
// Pourquoi: ESLint 9 ne lit plus .eslintrc.json par défaut et .eslintignore est retiré;
// eslint-plugin-react-refresh n'est pas (et n'a jamais été) une dépendance du projet.
// Mêmes règles qu'avant, sauf react/no-unescaped-entities (off: pages de contenu PT-PT,
// apostrophes et guillemets typographiques légitimes dans le texte JSX).
// Périmètre: code applicatif (client/src, shared). Les scripts Node de scripts/ ne sont pas
// typés et restent hors périmètre lint.
import tsPlugin from "@typescript-eslint/eslint-plugin";
import tsParser from "@typescript-eslint/parser";
import jsxA11y from "eslint-plugin-jsx-a11y";
import react from "eslint-plugin-react";
import reactHooks from "eslint-plugin-react-hooks";

export default [
  {
    ignores: ["**/node_modules/**", "**/dist/**", "**/build/**", "**/public/**", "**/*.config.js",
      "**/*.config.ts", "**/*.md", "**/*.json"],
  },
  {
    files: ["**/*.{ts,tsx}"],
    languageOptions: {
      parser: tsParser,
      ecmaVersion: "latest",
      sourceType: "module",
      parserOptions: { ecmaFeatures: { jsx: true } },
    },
    plugins: { "@typescript-eslint": tsPlugin, react, "react-hooks": reactHooks, "jsx-a11y": jsxA11y },
    rules: {
      ...tsPlugin.configs["eslint-recommended"].overrides[0].rules,
      ...tsPlugin.configs.recommended.rules,
      ...react.configs.recommended.rules,
      ...reactHooks.configs.recommended.rules,
      ...jsxA11y.configs.recommended.rules,
      "react/react-in-jsx-scope": "off",
      "react/prop-types": "off",
      "react/no-unescaped-entities": "off",
    },
    settings: { react: { version: "detect" } },
  },
];
