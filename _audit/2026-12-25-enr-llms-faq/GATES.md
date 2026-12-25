# GATES — ENR llms.txt FAQ courte (2026-12-25)

| CHECK | EXPECT | Commande |
|---|---|---|
| CH1 section FAQ présente | « ## Perguntas frequentes » = 1 | grep -c "^## Perguntas frequentes" client/public/llms.txt |
| CH2 grille canonique | 70 €/h + 30 € ; 100 €/h + 50 € ; 350 € | grep -E "70 €/h\|30 €\|100 €/h\|50 €\|350 €" |
| CH3 termes interdits / PT-BR | 0 | grep -ciE "preços fixos\|garantiz\|resposta rápida\|o único\|você\|orçamento (de graça)" |
| CH4 factures TRIESP | « TRIESP n.º 90062 » présent | grep -c "90062" |
| CH5 liens internes de la FAQ existants (snapshot) | 200 locaux | python3 - (os.path.exists sur client/public/<slug>.html) |
| CH6 build OK | exit 0 | pnpm build (ou script du repo) ; dist/client/llms.txt == source |
