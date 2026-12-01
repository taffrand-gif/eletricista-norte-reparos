/**
 * Configuration du service Plomberie
 * Modifier ces variables pour personnaliser le site
 */

export type ServiceType = 'plomberie' | 'electricite';

export interface ServiceConfig {
 type: ServiceType;
 name: string;
 businessName: string;
 phone: string;
 whatsappNumber: string;
 domain: string;
 googleAdsId: string;
 googleAdsConversionLabel: string;
 
 // Couleurs et design
 gradient: {
 from: string;
 to: string;
 };
 accentColor: string;
 
 // Contenu
 heroTitle: string;
 heroSubtitle: string;
 heroEmoji: string;
 serviceEmoji: string;
 
 // Services offerts
 services: string[];
 
 // Problèmes typiques (pour génération dynamique)
 commonProblems: string[];
}

// Configuration Plomberie (Canalizador Profissional)
export const plumberieConfig: ServiceConfig = {
 type: 'plomberie',
 name: 'Canalizador',
 businessName: 'Norte Reparos - Canalizador Profissional',
 phone: '+351928484451',
 whatsappNumber: '351928484451',
 domain: 'canalizador-norte-reparos.pt',
 googleAdsId: 'AW-17915870228',
 googleAdsConversionLabel: '+Lk1CO3R64gZEKvwk8c9',
 
 // Couleurs: BLEU (#1E88E5) + blanc + ORANGE (#FF6D00 pour CTA)
 gradient: {
 from: '#1E88E5', // Bleu principal
 to: '#0d47a1', // Bleu foncé
 },
 accentColor: '#FF6D00', // Orange pour CTA
 
 heroTitle: 'Água a Pingar? Cano Rebentado?',
 heroSubtitle: 'Canalizador em Bragança em 40 Minutos — 24h/7d. Sem quebrar azulejos. Preço dito antes de sair.',
 heroEmoji: '💧',
 serviceEmoji: '🔧',
 
 services: [
 'Desentupimentos',
 'Arranjo de Fugas de Água',
 'Instalação Sanitários',
 'Aquecimento Central',
 'Canalização Nova',
 'Urgências 24h',
 ],
 
 commonProblems: [
 'fuga de água',
 'entupimento WC',
 'torneira quebrada',
 'cano rebentado',
 'autoclismo avariado',
 'fuga cozinha',
 'entupimento pia',
 'caldeira sem água quente',
 'fuga casa de banho',
 'canalização entupida',
 'torneira a pingar',
 'fuga no teto',
 'entupimento ralo',
 'esquentador avariado',
 'fuga tubagem',
 // Termes de recherche plomberie supplémentaires
 'desentupimento urgente',
 'canalizador 24 horas',
 'fuga água parede',
 'cano entupido',
 'arranjo caldeira',
 'desentupir sanita',
 'canalizador perto de mim',
 'desentupimento esgotos',
 'arranjo autoclismo',
 'entupimento sanitário',
 'fuga água chão',
 'arranjo esquentador',
 'canalizador emergência',
 'desentupimento domingo',
 'canalizador barato',
 'arranjo canalização antiga',
 'desentupimento pia cozinha',
 'canalizador aldeias remotas',
 'fuga água jardim',
 'entupimento banheira',
 'arranjo torneira misturadora',
 'desentupimento lavatório',
 'fuga água piscina',
 'arranjo sistema aquecimento',
 'entupimento canalização exterior',
 ]};

// Configuration Electricidade (Eletricista Profissional)
// Alinhado com shared/siteConfig.ts e branches élec dos ternários
// (WhyWePublishPrices, PriceCalculatorWidget, etc. → cor #FF6B35, tel 932)
export const electriciteConfig: ServiceConfig = {
 type: 'electricite',
 name: 'Eletricista',
 businessName: 'Norte Reparos - Eletricista Profissional',
 phone: '+351932321892',
 whatsappNumber: '351932321892',
 domain: 'eletricista-norte-reparos.pt',
 googleAdsId: 'AW-17915870228',
 googleAdsConversionLabel: '+Lk1CO3R64gZEKvwk8c9',
 // Couleurs: ORANGE (#FF6B35) — alinhado com WhyWePublishPrices.tsx:8
 gradient: {
 from: '#FF6B35', // Orange principal
 to: '#cc4a1f', // Orange foncé
 },
 accentColor: '#FF6B35',
 heroTitle: 'Eletricista para instalação e reparação — Trás-os-Montes',
 heroSubtitle: 'Instalação, remodelação e diagnóstico elétrico ao seu domicílio. Orçamento por escrito antes de qualquer intervenção, garantia do fabricante nas peças.',
 heroEmoji: '⚡',
 serviceEmoji: '🔌',
 services: [
 'Reparação Avaria Elétrica',
 'Quadro Elétrico',
 'Instalação Elétrica',
 'Iluminação LED',
 'Diagnóstico Elétrico',
 'Urgências 24h',
 ],
 commonProblems: [
 'avaria elétrica',
 'disjuntor dispara',
 'curto-circuito',
 'quadro elétrico avariado',
 'tomada avariada',
 'sem luz',
 ],
};

// Configuration fixe para Norte-Reparos (Eletricidade - este repo)
export const ACTIVE_CONFIG = electriciteConfig;

// Liste des 12 villes prioritaires
export const CITIES = [
 {
 name: 'Alfândega da Fé',
 slug: 'alfandega-da-fe',
 district: 'Bragança'},
 {
 name: 'Bragança',
 slug: 'braganca',
 district: 'Bragança'},
 {
 name: 'Carrazeda de Ansiães',
 slug: 'carrazeda-de-ansiaes',
 district: 'Bragança'},
 {
 name: 'Freixo de Espada à Cinta',
 slug: 'freixo-de-espada-a-cinta',
 district: 'Bragança'},
 {
 name: 'Macedo de Cavaleiros',
 slug: 'macedo-de-cavaleiros',
 district: 'Bragança'},
 {
 name: 'Miranda do Douro',
 slug: 'miranda-do-douro',
 district: 'Bragança'},
 {
 name: 'Mirandela',
 slug: 'mirandela',
 district: 'Bragança'},
 {
 name: 'Mogadouro',
 slug: 'mogadouro',
 district: 'Bragança'},
 {
 name: 'Torre de Moncorvo',
 slug: 'torre-de-moncorvo',
 district: 'Bragança'},
 {
 name: 'Vila Flor',
 slug: 'vila-flor',
 district: 'Bragança'},
 {
 name: 'Vimioso',
 slug: 'vimioso',
 district: 'Bragança'},
 {
 name: 'Vinhais',
 slug: 'vinhais',
 district: 'Bragança'},
 // Villages de Mirandela (14)
 { name: 'Aguieiras', slug: 'aguieiras', district: 'Bragança', parentCity: 'Mirandela' },
 { name: 'Alvites', slug: 'alvites', district: 'Bragança', parentCity: 'Mirandela' },
 { name: 'Avantos', slug: 'avantos', district: 'Bragança', parentCity: 'Mirandela' },
 { name: 'Carvalhais', slug: 'carvalhais', district: 'Bragança', parentCity: 'Mirandela' },
 { name: 'Cedães', slug: 'cedaes', district: 'Bragança', parentCity: 'Mirandela' },
 { name: 'Cobro', slug: 'cobro', district: 'Bragança', parentCity: 'Mirandela' },
 { name: 'Fradizela', slug: 'fradizela', district: 'Bragança', parentCity: 'Mirandela' },
 { name: 'Mascarenhas', slug: 'mascarenhas', district: 'Bragança', parentCity: 'Mirandela' },
 { name: 'Múrias', slug: 'murias', district: 'Bragança', parentCity: 'Mirandela' },
 { name: 'Passos', slug: 'passos', district: 'Bragança', parentCity: 'Mirandela' },
 { name: 'Torre de Dona Chama', slug: 'torre-de-dona-chama', district: 'Bragança', parentCity: 'Mirandela' },
 { name: 'Vale de Gouvinhas', slug: 'vale-de-gouvinhas', district: 'Bragança', parentCity: 'Mirandela' },
 { name: 'Vale de Salgueiro', slug: 'vale-de-salgueiro', district: 'Bragança', parentCity: 'Mirandela' },
 { name: 'Vale de Telhas', slug: 'vale-de-telhas', district: 'Bragança', parentCity: 'Mirandela' },
 // Villages de Bragança (8)
 { name: 'Izeda', slug: 'izeda', district: 'Bragança', parentCity: 'Bragança' },
 { name: 'Coelhoso', slug: 'coelhoso', district: 'Bragança', parentCity: 'Bragança' },
 { name: 'Parada', slug: 'parada', district: 'Bragança', parentCity: 'Bragança' },
 { name: 'Castro de Avelãs', slug: 'castro-de-avelas', district: 'Bragança', parentCity: 'Bragança' },
 { name: 'Gostei', slug: 'gostei', district: 'Bragança', parentCity: 'Bragança' },
 { name: 'Grijó de Parada', slug: 'grijo-de-parada', district: 'Bragança', parentCity: 'Bragança' },
 { name: 'Macedo do Mato', slug: 'macedo-do-mato', district: 'Bragança', parentCity: 'Bragança' },
 { name: 'Salsas', slug: 'salsas', district: 'Bragança', parentCity: 'Bragança' },
 // Villages de Vinhais (4)
 { name: 'Agrochão', slug: 'agrochao', district: 'Bragança', parentCity: 'Vinhais' },
 { name: 'Ervedosa', slug: 'ervedosa', district: 'Bragança', parentCity: 'Vinhais' },
 { name: 'Santalha', slug: 'santalha', district: 'Bragança', parentCity: 'Vinhais' },
 { name: 'Vale de Janeiro', slug: 'vale-de-janeiro', district: 'Bragança', parentCity: 'Vinhais' },
 // Villages de Alfândega da Fé (6)
 { name: 'Agrobom', slug: 'agrobom', district: 'Bragança', parentCity: 'Alfândega da Fé' },
 { name: 'Cerejais', slug: 'cerejais', district: 'Bragança', parentCity: 'Alfândega da Fé' },
 { name: 'Gebelim', slug: 'gebelim', district: 'Bragança', parentCity: 'Alfândega da Fé' },
 { name: 'Sambade', slug: 'sambade', district: 'Bragança', parentCity: 'Alfândega da Fé' },
 { name: 'Sendim da Serra', slug: 'sendim-da-serra', district: 'Bragança', parentCity: 'Alfândega da Fé' },
 { name: 'Vilarelhos', slug: 'vilarelhos', district: 'Bragança', parentCity: 'Alfândega da Fé' },
 // Villages de Vila Flor (6)
 { name: 'Benlhevai', slug: 'benlhevai', district: 'Bragança', parentCity: 'Vila Flor' },
 { name: 'Candoso', slug: 'candoso', district: 'Bragança', parentCity: 'Vila Flor' },
 { name: 'Freixiel', slug: 'freixiel', district: 'Bragança', parentCity: 'Vila Flor' },
 { name: 'Samões', slug: 'samoes', district: 'Bragança', parentCity: 'Vila Flor' },
 { name: 'Sampaio', slug: 'sampaio', district: 'Bragança', parentCity: 'Vila Flor' },
 { name: 'Valtorno', slug: 'valtorno', district: 'Bragança', parentCity: 'Vila Flor' },
 // Villages de Mogadouro (13)
 { name: 'Azinhoso', slug: 'azinhoso', district: 'Bragança', parentCity: 'Mogadouro' },
 { name: 'Bemposta', slug: 'bemposta', district: 'Bragança', parentCity: 'Mogadouro' },
 { name: 'Bruçó', slug: 'bruco', district: 'Bragança', parentCity: 'Mogadouro' },
 { name: 'Castelo Branco', slug: 'castelo-branco', district: 'Bragança', parentCity: 'Mogadouro' },
 { name: 'Meirinhos', slug: 'meirinhos', district: 'Bragança', parentCity: 'Mogadouro' },
 { name: 'Paradela', slug: 'paradela', district: 'Bragança', parentCity: 'Mogadouro' },
 { name: 'Penas Roias', slug: 'penas-roias', district: 'Bragança', parentCity: 'Mogadouro' },
 { name: 'Peredo da Bemposta', slug: 'peredo-da-bemposta', district: 'Bragança', parentCity: 'Mogadouro' },
 { name: 'Saldanha', slug: 'saldanha', district: 'Bragança', parentCity: 'Mogadouro' },
 { name: 'Sendim', slug: 'sendim', district: 'Bragança', parentCity: 'Mogadouro' },
 { name: 'Soutelo', slug: 'soutelo', district: 'Bragança', parentCity: 'Mogadouro' },
 { name: 'Vale de Porco', slug: 'vale-de-porco', district: 'Bragança', parentCity: 'Mogadouro' },
 { name: 'Variz', slug: 'variz', district: 'Bragança', parentCity: 'Mogadouro' },
 // Villages de Vimioso (6)
 { name: 'Algoso', slug: 'algoso', district: 'Bragança', parentCity: 'Vimioso' },
 { name: 'Angueira', slug: 'angueira', district: 'Bragança', parentCity: 'Vimioso' },
 { name: 'Argozelo', slug: 'argozelo', district: 'Bragança', parentCity: 'Vimioso' },
 { name: 'Carção', slug: 'carcao', district: 'Bragança', parentCity: 'Vimioso' },
 { name: 'Matela', slug: 'matela', district: 'Bragança', parentCity: 'Vimioso' },
 { name: 'Santulhão', slug: 'santulhao', district: 'Bragança', parentCity: 'Vimioso' },
 // Villages de Torre de Moncorvo (6)
 { name: 'Adeganha', slug: 'adeganha', district: 'Bragança', parentCity: 'Torre de Moncorvo' },
 { name: 'Cabeça Boa', slug: 'cabeca-boa', district: 'Bragança', parentCity: 'Torre de Moncorvo' },
 { name: 'Cardanha', slug: 'cardanha', district: 'Bragança', parentCity: 'Torre de Moncorvo' },
 { name: 'Larinho', slug: 'larinho', district: 'Bragança', parentCity: 'Torre de Moncorvo' },
 { name: 'Mós', slug: 'mos', district: 'Bragança', parentCity: 'Torre de Moncorvo' },
 { name: 'Peredo dos Castelhanos', slug: 'peredo-dos-castelhanos', district: 'Bragança', parentCity: 'Torre de Moncorvo' },
 // Villages de Carrazeda de Ansiães (5)
 { name: 'Belver', slug: 'belver', district: 'Bragança', parentCity: 'Carrazeda de Ansiães' },
 { name: 'Lavandeira', slug: 'lavandeira', district: 'Bragança', parentCity: 'Carrazeda de Ansiães' },
 { name: 'Linhares', slug: 'linhares', district: 'Bragança', parentCity: 'Carrazeda de Ansiães' },
 { name: 'Parambos', slug: 'parambos', district: 'Bragança', parentCity: 'Carrazeda de Ansiães' },
 { name: 'Seixo de Ansiães', slug: 'seixo-de-ansiaes', district: 'Bragança', parentCity: 'Carrazeda de Ansiães' },
 // Nouvelles villes principales
 { name: 'Valpaços', slug: 'valpacos', district: 'Vila Real' },
 { name: 'Murça', slug: 'murca', district: 'Vila Real' },
 { name: 'Vila Nova de Foz Côa', slug: 'vila-nova-de-foz-coa', district: 'Guarda' },
 // Villages de Valpaços (6)
 { name: 'Carrazedo de Montenegro', slug: 'carrazedo-de-montenegro', district: 'Vila Real', parentCity: 'Valpaços' },
 { name: 'Jou', slug: 'jou', district: 'Vila Real', parentCity: 'Valpaços' },
 { name: 'Possacos', slug: 'possacos', district: 'Vila Real', parentCity: 'Valpaços' },
 { name: 'Santa Valha', slug: 'santa-valha', district: 'Vila Real', parentCity: 'Valpaços' },
 { name: 'Vassal', slug: 'vassal', district: 'Vila Real', parentCity: 'Valpaços' },
 { name: 'Vales', slug: 'vales', district: 'Vila Real', parentCity: 'Valpaços' },
 // Villages de Murça (3)
 { name: 'Candedo', slug: 'candedo', district: 'Vila Real', parentCity: 'Murça' },
 { name: 'Noura', slug: 'noura', district: 'Vila Real', parentCity: 'Murça' },
 { name: 'Palheiros', slug: 'palheiros', district: 'Vila Real', parentCity: 'Murça' },
 // Villages de Vila Nova de Foz Côa (6)
 { name: 'Almendra', slug: 'almendra', district: 'Guarda', parentCity: 'Vila Nova de Foz Côa' },
 { name: 'Castelo Melhor', slug: 'castelo-melhor', district: 'Guarda', parentCity: 'Vila Nova de Foz Côa' },
 { name: 'Cedovim', slug: 'cedovim', district: 'Guarda', parentCity: 'Vila Nova de Foz Côa' },
 { name: 'Horta', slug: 'horta', district: 'Guarda', parentCity: 'Vila Nova de Foz Côa' },
 { name: 'Muxagata', slug: 'muxagata', district: 'Guarda', parentCity: 'Vila Nova de Foz Côa' },
 { name: 'Touça', slug: 'touca', district: 'Guarda', parentCity: 'Vila Nova de Foz Côa' },
];
