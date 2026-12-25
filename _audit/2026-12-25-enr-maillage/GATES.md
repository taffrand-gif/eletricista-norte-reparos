# GATES — ENR maillage 2026-12-25

## Objectif

Rendre les URL de l’audit production atteignables en ≤3 clics depuis `/`, sans modifier les métadonnées ni les breadcrumbs. PR Draft uniquement ; merge = GO Filipe.

## Base et population

- BASE : `origin/main` = `81764720502954bbfb790ca4b76268a790310503` (PR #849 incluse).
- Audit production en lecture seule : ENR 571 indexables, 30 orphelins, 41 pages unreachable, 96 pages unreachable ou >3 clics.
- Worktree : `/tmp/enr-maillage-wt-20261225` ; branche : `lot/enr-maillage-20261225`.
- `baseline_local.json` mesure main #849 : 572/572 HTML connus (incluant `/blog`), **2 orphelins, 2 unreachable** (`/eletricista-barqueiros`, `/eletricista-queiriz`) ; les autres 39 URL prod sont déjà atteignables. Résultat après lot : 0 orphelin et 0 unreachable dans cette population. Le crawl prod fourni reste la référence historique, pas une baseline locale.
- Population du gate : les 41 URL unreachable ci-dessous plus `/blog` (orphelin), soit 42 cibles, figées sur la liste production. Les chiffres prod restent NON VÉRIFIÉS avant merge.

## Changement prévu

Ajout d’un bloc sobre « Guias e artigos do blog » dans le footer global et dans le footer de l’accueil statique, avec **28 liens internes** : `/blog`, 25 articles ciblés, `/eletricista-barqueiros`, `/eletricista-queiriz`. L’index blog existant liste les 39 articles unreachable ; les autres cibles le sont en 2 clics.

Fichiers prévus : `client/src/components/Footer.tsx`, `client/public/home.html`, ce GATES et ses preuves. Aucun article édité, aucune route créée, aucun changement du sitemap/whitelist/robots/canonicals/titres/descriptions/breadcrumb.

## CHECK / EXPECT

| CHECK | EXPECT |
|---|---|
| `git diff --check` | exit 0 |
| `npm run build` | exit 0, régénération/synchronisation/assets OK |
| `python3 scripts/f0_blog_index.py --check` | témoin HEAD préexistant : exit 1, `deja_lies=268 ajoutes=471 couverts=739/739` ; l’index complet est généré par `inject_hub_static.py`, aucun de ces deux fichiers modifié |
| Existence des fichiers cibles | 42/42 sources HTML existantes (41 unreachable + blog), extension `.html` uniquement côté fichier |
| Bloc ajouté | 28 URL distinctes, dont 26 hrefs nouvelles (`/blog` est déjà lié dans le footer existant), chemins propres sans `.html`, toutes cibles connues |
| Footer TSX / footer home statique | mêmes 28 hrefs, aucune modification du head |
| BFS local `<a href>` depuis `/` | 42/42 cibles à profondeur ≤3 ; baseline locale main #849 : 2 unreachable → 0 (39/41 déjà corrigées) |
| Mesure locale, population de 572 URL inchangée | baseline main #849 : 2 orphelins / 2 unreachable ; après : 0 / 0 ; les 39 URL prod déjà corrigées ne sont pas recomptées comme nouvelles |
| Pre-commit maillage-gate | exit 0 ; corriger toute cible 404 |
| Git/PR | un commit, trailer Manus, branche distante dédiée, PR Draft ; aucun push main / merge |

## URL cibles et sources ajoutées

Les 41 articles unreachable ci-dessous sont atteignables via `/blog` en 2 clics ; 25 sont aussi directement listés dans le nouveau bloc. Les deux pages racine (`/eletricista-barqueiros`, `/eletricista-queiriz`) sont directement ajoutées. `/blog` est ajouté au footer pour supprimer son manque de lien entrant statique. Textes : H1 existants, retours à la ligne normalisés ; aucune nouvelle revendication commerciale. Chemins propres sans extension dans le HTML.

| Cible (chemin propre) | Source ajoutée / chemin depuis `/` | URL audit | Texte existant utilisé |
|---|---|---|---|
| `/blog` | `/` → `/blog` → `/blog` | `https://eletricista-norte-reparos.pt/blog` | Blog — 794 Artigos |
| `/blog/aquecimento-eletrico-vs-gas` | `/` → article → `/blog/aquecimento-eletrico-vs-gas` | `https://eletricista-norte-reparos.pt/blog/aquecimento-eletrico-vs-gas` | Aquecimento Elétrico vs Gás: Comparação Completa |
| `/blog/automacao-residencial-casa-inteligente` | `/` → `/blog` → `/blog/automacao-residencial-casa-inteligente` | `https://eletricista-norte-reparos.pt/blog/automacao-residencial-casa-inteligente` | Automação Residencial em Trás-os-Montes |
| `/blog/cabo-eletrico-seccoes` | `/` → article → `/blog/cabo-eletrico-seccoes` | `https://eletricista-norte-reparos.pt/blog/cabo-eletrico-seccoes` | Cabo Elétrico: Tipos, Secções + Quando Usar Cada Um |
| `/blog/camera-termica-diagnostico-eletrico` | `/` → `/blog` → `/blog/camera-termica-diagnostico-eletrico` | `https://eletricista-norte-reparos.pt/blog/camera-termica-diagnostico-eletrico` | Camera Térmica Diagnóstico Elétrico |
| `/blog/classificacao-ip-casa-banho` | `/` → article → `/blog/classificacao-ip-casa-banho` | `https://eletricista-norte-reparos.pt/blog/classificacao-ip-casa-banho` | Classificação IP em Casa de Banho: O Que Significa |
| `/blog/conversar-e-redes-guia` | `/` → article → `/blog/conversar-e-redes-guia` | `https://eletricista-norte-reparos.pt/blog/conversar-e-redes-guia` | Como Conversar com a E-Redes: Guia Passo a Passo |
| `/blog/custo-reparacao-eletrica-torre-moncorvo` | `/` → `/blog` → `/blog/custo-reparacao-eletrica-torre-moncorvo` | `https://eletricista-norte-reparos.pt/blog/custo-reparacao-eletrica-torre-moncorvo` | Quanto Custa Reparar Instalação Elétrica em Torre de Moncorvo |
| `/blog/diferencial-dispara-como-resolver` | `/` → article → `/blog/diferencial-dispara-como-resolver` | `https://eletricista-norte-reparos.pt/blog/diferencial-dispara-como-resolver` | Diferencial Dispara: 6 Causas + Como Testar |
| `/blog/domotica-casa-inteligente-guia` | `/` → article → `/blog/domotica-casa-inteligente-guia` | `https://eletricista-norte-reparos.pt/blog/domotica-casa-inteligente-guia` | Domótica Casa Inteligente: Guia Completo 2026 |
| `/blog/eletricidade-chuveiro-perigo` | `/` → article → `/blog/eletricidade-chuveiro-perigo` | `https://eletricista-norte-reparos.pt/blog/eletricidade-chuveiro-perigo` | Eletricidade Chuveiro Perigo |
| `/blog/humidade-instalacao-eletrica` | `/` → article → `/blog/humidade-instalacao-eletrica` | `https://eletricista-norte-reparos.pt/blog/humidade-instalacao-eletrica` | Humidade Instalação Elétrica |
| `/blog/instalacao-eletrica-casa-antiga-renovacao` | `/` → article → `/blog/instalacao-eletrica-casa-antiga-renovacao` | `https://eletricista-norte-reparos.pt/blog/instalacao-eletrica-casa-antiga-renovacao` | Renovação Elétrica em Casas Antigas de Trás-os-Montes |
| `/blog/instalacao-led-sabrosa` | `/` → article → `/blog/instalacao-led-sabrosa` | `https://eletricista-norte-reparos.pt/blog/instalacao-led-sabrosa` | Instalação de LED em Sabrosa |
| `/blog/instalacao-tomadas-braganca` | `/` → article → `/blog/instalacao-tomadas-braganca` | `https://eletricista-norte-reparos.pt/blog/instalacao-tomadas-braganca` | Instalação de Tomadas em Bragança |
| `/blog/instalacao-tomadas-lagoaca` | `/` → article → `/blog/instalacao-tomadas-lagoaca` | `https://eletricista-norte-reparos.pt/blog/instalacao-tomadas-lagoaca` | Instalação de Tomadas em Lagoaça |
| `/blog/instalacao-tomadas-murca` | `/` → article → `/blog/instalacao-tomadas-murca` | `https://eletricista-norte-reparos.pt/blog/instalacao-tomadas-murca` | Instalação de Tomadas em Murça |
| `/blog/instalacao-tomadas-ribeira-pena` | `/` → article → `/blog/instalacao-tomadas-ribeira-pena` | `https://eletricista-norte-reparos.pt/blog/instalacao-tomadas-ribeira-pena` | Instalação de Tomadas em Ribeira de Pena |
| `/blog/instalacao-tomadas-torre-moncorvo` | `/` → article → `/blog/instalacao-tomadas-torre-moncorvo` | `https://eletricista-norte-reparos.pt/blog/instalacao-tomadas-torre-moncorvo` | Instalação de Tomadas em Torre de Moncorvo |
| `/blog/instalacao-videoporteiro-chaves` | `/` → `/blog` → `/blog/instalacao-videoporteiro-chaves` | `https://eletricista-norte-reparos.pt/blog/instalacao-videoporteiro-chaves` | Instalação Videoporteiro em Chaves |
| `/blog/instalacao-videoporteiro-macedo-cavaleiros` | `/` → article → `/blog/instalacao-videoporteiro-macedo-cavaleiros` | `https://eletricista-norte-reparos.pt/blog/instalacao-videoporteiro-macedo-cavaleiros` | Instalação Videoporteiro em Macedo de Cavaleiros |
| `/blog/instalacao-videoporteiro-monforte-rio-livre` | `/` → article → `/blog/instalacao-videoporteiro-monforte-rio-livre` | `https://eletricista-norte-reparos.pt/blog/instalacao-videoporteiro-monforte-rio-livre` | Instalação Videoporteiro em Monforte de Rio Livre |
| `/blog/instalacao-videoporteiro-montalegre` | `/` → article → `/blog/instalacao-videoporteiro-montalegre` | `https://eletricista-norte-reparos.pt/blog/instalacao-videoporteiro-montalegre` | Instalação Videoporteiro em Montalegre |
| `/blog/instalacao-videoporteiro-regua` | `/` → article → `/blog/instalacao-videoporteiro-regua` | `https://eletricista-norte-reparos.pt/blog/instalacao-videoporteiro-regua` | Instalação Videoporteiro em Peso da Régua |
| `/blog/instalacao-videoporteiro-santa-marta-penaguiao` | `/` → article → `/blog/instalacao-videoporteiro-santa-marta-penaguiao` | `https://eletricista-norte-reparos.pt/blog/instalacao-videoporteiro-santa-marta-penaguiao` | Instalação Videoporteiro em Santa Marta de Penaguião |
| `/blog/luzes-piscam-em-casa-causas` | `/` → article → `/blog/luzes-piscam-em-casa-causas` | `https://eletricista-norte-reparos.pt/blog/luzes-piscam-em-casa-causas` | Luzes Piscam Em Casa Causas |
| `/blog/problemas-eletricos-inverno-carrazeda-ansiaes` | `/` → article → `/blog/problemas-eletricos-inverno-carrazeda-ansiaes` | `https://eletricista-norte-reparos.pt/blog/problemas-eletricos-inverno-carrazeda-ansiaes` | Problemas Elétricos no Inverno em Carrazeda de Ansiães |
| `/blog/problemas-eletricos-inverno-torre-moncorvo` | `/` → `/blog` → `/blog/problemas-eletricos-inverno-torre-moncorvo` | `https://eletricista-norte-reparos.pt/blog/problemas-eletricos-inverno-torre-moncorvo` | Problemas Elétricos no Inverno em Torre de Moncorvo |
| `/blog/protecao-sobrecargas-eletricas-casa` | `/` → `/blog` → `/blog/protecao-sobrecargas-eletricas-casa` | `https://eletricista-norte-reparos.pt/blog/protecao-sobrecargas-eletricas-casa` | Como Proteger a Sua Casa de Sobrecargas Elétricas |
| `/blog/quadro-eletrico-antigo-chaves-substituir` | `/` → article → `/blog/quadro-eletrico-antigo-chaves-substituir` | `https://eletricista-norte-reparos.pt/blog/quadro-eletrico-antigo-chaves-substituir` | Quadro Elétrico Antigo em Chaves: Quando Substituir? |
| `/blog/quadro-eletrico-antigo-mogadouro-substituir` | `/` → `/blog` → `/blog/quadro-eletrico-antigo-mogadouro-substituir` | `https://eletricista-norte-reparos.pt/blog/quadro-eletrico-antigo-mogadouro-substituir` | Quadro Elétrico Antigo em Mogadouro: quando substituir |
| `/blog/reparacao-quadro-eletrico-mogadouro` | `/` → article → `/blog/reparacao-quadro-eletrico-mogadouro` | `https://eletricista-norte-reparos.pt/blog/reparacao-quadro-eletrico-mogadouro` | Reparação Quadro Elétrico em Mogadouro |
| `/blog/reparacao-quadro-eletrico-torre-moncorvo` | `/` → `/blog` → `/blog/reparacao-quadro-eletrico-torre-moncorvo` | `https://eletricista-norte-reparos.pt/blog/reparacao-quadro-eletrico-torre-moncorvo` | Reparação Quadro Elétrico em Torre de Moncorvo |
| `/blog/tarifario-bi-horario-compensa` | `/` → article → `/blog/tarifario-bi-horario-compensa` | `https://eletricista-norte-reparos.pt/blog/tarifario-bi-horario-compensa` | Tarifário Bi-Horário: Vale a Pena em 2026? Cálculo Real |
| `/blog/top-5-problemas-eletricos-boticas` | `/` → `/blog` → `/blog/top-5-problemas-eletricos-boticas` | `https://eletricista-norte-reparos.pt/blog/top-5-problemas-eletricos-boticas` | Top 5 Problemas Elétricos em Boticas |
| `/blog/top-5-problemas-eletricos-carrazeda-ansiaes` | `/` → `/blog` → `/blog/top-5-problemas-eletricos-carrazeda-ansiaes` | `https://eletricista-norte-reparos.pt/blog/top-5-problemas-eletricos-carrazeda-ansiaes` | Top 5 Problemas Elétricos em Carrazeda de Ansiães |
| `/blog/top-5-problemas-eletricos-freixo-espada-cinta` | `/` → `/blog` → `/blog/top-5-problemas-eletricos-freixo-espada-cinta` | `https://eletricista-norte-reparos.pt/blog/top-5-problemas-eletricos-freixo-espada-cinta` | Top 5 Problemas Elétricos em Freixo de Espada à Cinta |
| `/blog/top-5-problemas-eletricos-torre-moncorvo` | `/` → `/blog` → `/blog/top-5-problemas-eletricos-torre-moncorvo` | `https://eletricista-norte-reparos.pt/blog/top-5-problemas-eletricos-torre-moncorvo` | Top 5 Problemas Elétricos em Torre de Moncorvo |
| `/blog/top-5-problemas-eletricos-vila-flor` | `/` → `/blog` → `/blog/top-5-problemas-eletricos-vila-flor` | `https://eletricista-norte-reparos.pt/blog/top-5-problemas-eletricos-vila-flor` | Top 5 Problemas Elétricos em Vila Flor |
| `/blog/ups-para-casa` | `/` → `/blog` → `/blog/ups-para-casa` | `https://eletricista-norte-reparos.pt/blog/ups-para-casa` | Ups Para Casa |
| `/eletricista-barqueiros` | `/` → `/blog` → `/eletricista-barqueiros` | `https://eletricista-norte-reparos.pt/eletricista-barqueiros` | Eletricista em Barqueiros |
| `/eletricista-queiriz` | `/` → `/blog` → `/eletricista-queiriz` | `https://eletricista-norte-reparos.pt/eletricista-queiriz` | Eletricista em Queiriz |


## NON VÉRIFIÉ

Recrawl production après merge, déploiement Preview/DOM/consentement, IndexNow/GSC. La simulation locale ne prouve ni HTTP production ni indexation. Gate indépendant final non réalisé : livraison en Draft.
