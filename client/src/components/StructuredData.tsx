// Componente Structured Data (Schema.org)
// Schema Markup LocalBusiness: Plumber para norte-reparos, Electrician para norte-reparos
import { useEffect } from 'react';
import { useSite } from '@/contexts/SiteContext';
import { useLocation as useWouterLocation } from 'wouter';
import { useLocation } from '@/contexts/LocationContext';
import { businessInfo, getCityAddress } from '@/../../shared/napConfig';
export default function StructuredData() {
 const { config } = useSite();
 const [location] = useWouterLocation();
 const { getCurrentCity } = useLocation();
 useEffect(() => {
 // Remover scripts existentes — EXCETO o bloco de credencial DGEG
 // (data-dgeg-cert), injetado no HTML estático para ser legível SEM
 // execução de JavaScript (crawlers IA). Sem este :not(), a hidratação
 // apagava a credencial TRIESP 90062 para os clientes que executam JS.
 const existingScripts = document.querySelectorAll('script[type="application/ld+json"]:not([data-dgeg-cert])');
 existingScripts.forEach(script => script.remove());
 const businessType = 'Electrician';
 const serviceName = 'Eletricista';
 const detectedCity = getCurrentCity();
 // Não adicionar FAQPage nas páginas cidade (CityServicePage já tem seu próprio FAQPage)
 // Pattern: /:service-:city (ex: /eletricista-lamego, /instalacao-eletrica-braganca)
 const isCityServicePage = location.match(/\/[a-z-]+-[a-z-]+$/);
 const shouldIncludeFAQ = !isCityServicePage;
 // Lista das 10 cidades servidas
 const citiesServed = [
 // Proximidade Macedo (<20km)
 "Trás-os-Montes", "Alfândega da Fé", "Carrazeda de Ansiães", "Vila Flor",
 // Raio 20-40km
 "Mirandela", "Bragança", "Vimioso", "Valpaços", "Murça", "Torre de Moncorvo", "Mogadouro", "Vinhais",
 // Raio 40-60km
 "Freixo de Espada à Cinta", "Miranda do Douro",
 // Raio 60-90km
 "Chaves", "Vila Real", "Montalegre", "Boticas", "Alijó", "Sabrosa", "Ribeira de Pena", "Vila Pouca de Aguiar",
 // Raio 125 km = marge sous la limite de 130 km par route
 "Lamego", "Peso da Régua", "Mesão Frio", "Tabuaço", "Armamar",
 "Vila Nova de Foz Côa", "Sernancelhe", "Penedono", "São João da Pesqueira", "Mondim de Basto"
 ];
 // LocalBusiness Schema enriquecido
 const localBusinessSchema = {
 "@context": "https://schema.org",
 "@type": businessType,
 "@id": `https://${config.domain}/#organization`,
 "name": "Norte Reparos",
 "alternateName": serviceName,
 "description": `${config.description} Atualmente a servir ${detectedCity} e região.`,
 "slogan": `Serviço 24h/7d em ${detectedCity} • Orçamento por escrito`,
 "url": `https://${config.domain}`,
 "telephone": businessInfo.phone,
 "email": config.email,
 "priceRange":"€€",
 "image": `https://${config.domain}${config.seo.ogImage}`,
 "logo": `https://${config.domain}/logo.png`,
 "address": {
 "@type": "PostalAddress",
 "streetAddress": businessInfo.baseAddress.streetAddress,
 "addressLocality": businessInfo.baseAddress.addressLocality,
 "addressRegion": businessInfo.baseAddress.addressRegion,
 "postalCode": businessInfo.baseAddress.postalCode,
 "addressCountry": businessInfo.baseAddress.addressCountry
 },
 "geo": {
 "@type": "GeoCoordinates",
 "latitude": "41.5362124",
 "longitude": "-6.9560267"
 },
 "areaServed": [
 {
 "@type": "GeoCircle",
 "geoMidpoint": {
 "@type": "GeoCoordinates",
 "latitude": "41.5362124",
 "longitude": "-6.9560267"
 },
 "geoRadius": "125000"
 },
 {
 "@type": "City",
 "name": detectedCity,
 "containedInPlace": {
 "@type": "AdministrativeArea",
 "name": "Trás-os-Montes"
 }
 },
 ...citiesServed.map(city => ({
 "@type": "City",
 "name": city,
 "containedInPlace": {
 "@type": "AdministrativeArea",
 "name": "Trás-os-Montes"
 }
 }))
 ],
 "openingHoursSpecification": {
 "@type": "OpeningHoursSpecification",
 "dayOfWeek": [
 "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"
 ],
 "opens": "00:00",
 "closes": "23:59"
 },
 "hasMap": `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(businessInfo.baseAddress.addressLocality + ', Portugal')}`,
 "serviceArea": {
 "@type": "GeoCircle",
 "geoMidpoint": {
 "@type": "GeoCoordinates",
 "latitude": "41.5362124",
 "longitude": "-6.9560267"
 },
 "geoRadius": "125000"
 },
 "hasOfferCatalog": {
 "@type": "OfferCatalog",
 "name": "Serviços de Eletricista",
 "itemListElement": config.services.map((service, index) => ({
 "@type": "Offer",
 "position": index + 1,
 "itemOffered": {
 "@type": "Service",
 "name": service.label,
 "description": `${service.label} profissional em Trás-os-Montes`,
 "provider": {
 "@id": `https://${config.domain}/#organization`
 }
 },
 "priceSpecification": {
 "@type": "PriceSpecification",
 "priceCurrency": "EUR",
 "price": service.basePrice?.toString() || "50"
 },
 "availability": "https://schema.org/InStock",
 "availableAtOrFrom": {
 "@id": `https://${config.domain}/#organization`
 }
 }))
 },
 "foundingDate": config.company.yearEstablished,
 "knowsLanguage": ["pt-PT"],
 "currenciesAccepted": "EUR",
 "paymentAccepted": ["Cash", "Credit Card", "Bank Transfer", "MB WAY"],
 "makesOffer": config.services.map(service => ({
 "@type": "Offer",
 "itemOffered": {
 "@type": "Service",
 "name": service.label,
 "provider": {
 "@id": `https://${config.domain}/#organization`
 }
 }
 }))
 };
 // Service Schema (geral)
 const serviceSchema = {
 "@context": "https://schema.org",
 "@type": "Service",
 "serviceType": config.serviceType,
 "provider": {
 "@id": `https://${config.domain}/#organization`
 },
 "areaServed": citiesServed.map(city => ({
 "@type": "City",
 "name": city
 })),
 "hasOfferCatalog": {
 "@type": "OfferCatalog",
 "name": `Serviços de ${config.serviceType}`,
 "itemListElement": config.services.map((service, index) => ({
 "@type": "Offer",
 "position": index + 1,
 "itemOffered": {
 "@type": "Service",
 "name": service.label,
 "description": `${service.label} profissional em Trás-os-Montes`,
 "provider": {
 "@id": `https://${config.domain}/#organization`
 }
 },
 "priceSpecification": {
 "@type": "PriceSpecification",
 "priceCurrency": "EUR",
 "price": service.basePrice.toString()
 }
 }))
 },
 "availableChannel": {
 "@type": "ServiceChannel",
 "servicePhone": {
 "@type": "ContactPoint",
 "telephone": `+351${config.phone.replace(/\s/g, '')}`,
 "contactType": "customer service",
 "areaServed": "PT",
 "availableLanguage": "Portuguese",
 "hoursAvailable": {
 "@type": "OpeningHoursSpecification",
 "dayOfWeek": [
 "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"
 ],
 "opens": "00:00",
 "closes": "23:59"
 }
 }
 }
 };
 // Service Schema específico para as páginas cidade
 const getCityServiceSchema = () => {
 const cityPages = [
 { path: '/eletricista-chaves', city: 'Chaves' },
 { path: '/eletricista-braganca', city: 'Bragança' },
 { path: '/eletricista-mirandela', city: 'Mirandela' },
 { path: '/eletricista-macedo-de-cavaleiros', city: 'Trás-os-Montes' },
 { path: '/eletricista-valpacos', city: 'Valpaços' },
 { path: '/eletricista-vinhais', city: 'Vinhais' },
 { path: '/eletricista-miranda-douro', city: 'Miranda do Douro' },
 { path: '/eletricista-mogadouro', city: 'Mogadouro' },
 { path: '/eletricista-torre-moncorvo', city: 'Torre de Moncorvo' },
 { path: '/eletricista-freixo-espada-cinta', city: 'Freixo de Espada à Cinta' }
 ];
 const currentCity = cityPages.find(page => location === page.path);
 if (!currentCity) return null;
 return {
 "@context": "https://schema.org",
 "@type": "Service",
 "name": `${serviceName} em ${currentCity.city}`,
 "description": `${serviceName} profissional em ${currentCity.city}, Trás-os-Montes. Serviço 24h, urgências, sem compromisso.`,
 "provider": {
 "@id": `https://${config.domain}/#organization`
 },
 "areaServed": {
 "@type": "City",
 "name": currentCity.city
 },
 "serviceType": config.serviceType,
 "offers": {
 "@type": "Offer",
 "priceCurrency": "EUR",
 "priceSpecification": {
 "@type": "PriceSpecification",
 "priceCurrency": "EUR",
 "price": "70",
 "description": "70 €/hora + deslocação 30 € em dias úteis (9h–18h); 100 €/hora + deslocação 50 € à noite (18h–9h), fins de semana e feriados. Cada hora começada é devida."
 }
 },
 "availableChannel": {
 "@type": "ServiceChannel",
 "servicePhone": {
 "@type": "ContactPoint",
 "telephone": `+351${config.phone.replace(/\s/g, '')}`,
 "contactType": "customer service"
 }
 }
 };
 };
 // Reviews Schema melhorado
 // WebSite Schema
 const websiteSchema = {
 "@context": "https://schema.org",
 "@type": "WebSite",
 "url": `https://${config.domain}`,
 "name": config.name,
 "description": config.description,
 "inLanguage": "pt-PT",
 "publisher": {
 "@id": `https://${config.domain}/#organization`
 }
 };
 // Organization Schema enrichi
 const organizationSchema = {
 "@context": "https://schema.org",
 "@type": "Organization",
 "@id": `https://${config.domain}/#organization`,
 "name": "Norte Reparos",
 "url": `https://${config.domain}`,
 "logo": {
 "@type": "ImageObject",
 "url": `https://${config.domain}/logo.png`,
 "width": "512",
 "height": "512"
 },
 "image": `https://${config.domain}${config.seo.ogImage}`,
 "description": config.description,
 "email": config.email,
 "telephone": `+351${config.phone.replace(/\s/g, '')}`,
 "foundingDate": config.company.yearEstablished,
 "address": {
 "@type": "PostalAddress",
 "streetAddress": businessInfo.baseAddress.streetAddress,
 "addressLocality": businessInfo.baseAddress.addressLocality,
 "addressRegion": businessInfo.baseAddress.addressRegion,
 "postalCode": businessInfo.baseAddress.postalCode,
 "addressCountry": businessInfo.baseAddress.addressCountry
 },
 "geo": {
 "@type": "GeoCoordinates",
 "latitude": "41.5362124",
 "longitude": "-6.9560267"
 },
 "areaServed": {
 "@type": "AdministrativeArea",
 "name": "Trás-os-Montes",
 "containedInPlace": {
 "@type": "Country",
 "name": "Portugal"
 }
 },
 "contactPoint": [
 {
 "@type": "ContactPoint",
 "telephone": `+351${config.phone.replace(/\s/g, '')}`,
 "contactType": "customer service",
 "areaServed": "PT",
 "availableLanguage": ["Portuguese"],
 "hoursAvailable": {
 "@type": "OpeningHoursSpecification",
 "dayOfWeek": [
 "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"
 ],
 "opens": "00:00",
 "closes": "23:59"
 }
 },
 {
 "@type": "ContactPoint",
 "telephone": `+351${config.phone.replace(/\s/g, '')}`,
 "contactType": "emergency",
 "areaServed": "PT",
 "availableLanguage": ["Portuguese"],
 "hoursAvailable": {
 "@type": "OpeningHoursSpecification",
 "dayOfWeek": [
 "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"
 ],
 "opens": "00:00",
 "closes": "23:59"
 }
 }
 ],
 "sameAs": [
 `https://wa.me/${config.whatsapp || '351932321892'}?text=${encodeURIComponent(config.whatsappMessage)}`
 ],
 "priceRange":"€€",
 "currenciesAccepted": "EUR",
 "paymentAccepted": ["Cash", "Credit Card", "Bank Transfer", "MB WAY"],
 "knowsLanguage": ["pt-PT"],
 "slogan": "Serviço 24h/7d em Trás-os-Montes • Orçamento por escrito"
 };
 // FAQ Schema enriquecido
 const faqSchema = {
 "@context": "https://schema.org",
 "@type": "FAQPage",
 "mainEntity": [
 {
 "@type": "Question",
 "name": `Qual é o horário de atendimento do ${config.serviceType}?`,
 "acceptedAnswer": {
 "@type": "Answer",
 "text": "Atendimento por telefone durante o horário comercial. Para questões urgentes fora de horário, deixe mensagem e respondemos assim que possível."
 }
 },

 {
 "@type": "Question",
 "name": "Qual é a zona de cobertura?",
 "acceptedAnswer": {
 "@type": "Answer",
 "text": "Servimos localidades até 130 km por estrada a partir de Macedo de Cavaleiros, incluindo Bragança, Mirandela, Trás-os-Montes, Miranda do Douro, Vinhais, Chaves, Vila Real, Mogadouro, Torre de Moncorvo, Freixo de Espada à Cinta, Valpaços e Alfândega da Fé."
 }
 },
 {
 "@type": "Question",
 "name": "Quanto custa uma intervenção?",
 "acceptedAnswer": {
 "@type": "Answer",
 "text": "Os preços variam conforme o serviço e a localização. O orçamento é sempre fornecido por escrito antes de qualquer intervenção, sem compromisso."
 }
 },
 {
 "@type": "Question",
 "name": "Têm certificação profissional?",
 "acceptedAnswer": {
 "@type": "Answer",
 "text": "Sim, somos eletricistas com vasta experiência comprovada na região. Trabalhamos com equipamento profissional Fluke e FLIR, e fazemos o trabalho detalhado da instalação."
 }
 }
 ]
 };
 // BreadcrumbList Schema dinâmico
 const getBreadcrumbSchema = () => {
 const breadcrumbItems = [
 {
 "@type": "ListItem",
 "position": 1,
 "name": "Home",
 "item": `https://${config.domain}`
 }
 ];
 // Páginas cidade
 const cityPages = [
 { path: '/eletricista-chaves', city: 'Chaves' },
 { path: '/eletricista-braganca', city: 'Bragança' },
 { path: '/eletricista-mirandela', city: 'Mirandela' },
 { path: '/eletricista-macedo-de-cavaleiros', city: 'Trás-os-Montes' },
 { path: '/eletricista-valpacos', city: 'Valpaços' },
 { path: '/eletricista-vinhais', city: 'Vinhais' },
 { path: '/eletricista-miranda-douro', city: 'Miranda do Douro' },
 { path: '/eletricista-mogadouro', city: 'Mogadouro' },
 { path: '/eletricista-torre-moncorvo', city: 'Torre de Moncorvo' },
 { path: '/eletricista-freixo-espada-cinta', city: 'Freixo de Espada à Cinta' }
 ];
 const currentCity = cityPages.find(page => location === page.path);
 if (currentCity) {
 breadcrumbItems.push({
 "@type": "ListItem",
 "position": 2,
 "name": config.serviceType,
 "item": `https://${config.domain}/servicos`
 });
 breadcrumbItems.push({
 "@type": "ListItem",
 "position": 3,
 "name": `${serviceName} em ${currentCity.city}`,
 "item": `https://${config.domain}${location}`
 });
 } else if (location !== '/') {
 // Para todas as outras páginas
 const pageTitles: Record<string, string> = {
 '/urgencias-24h': 'Urgências 24h',
 '/simulador-preco': 'Simulador de Preço',
 '/servicos-restauracao': 'Serviços para Restauração',
 '/servicos-hotelaria': 'Serviços para Hotelaria',
 '/servicos-condominios': 'Serviços para Condomínios',
 '/contactos': 'Contactos',
 '/sobre': 'Sobre Nós',
 '/blog': 'Blog'
 };
 const pageTitle = pageTitles[location] || location.split('/').pop()?.replace(/-/g, ' ');
 if (pageTitle) {
 breadcrumbItems.push({
 "@type": "ListItem",
 "position": 2,
 "name": pageTitle.charAt(0).toUpperCase() + pageTitle.slice(1),
 "item": `https://${config.domain}${location}`
 });
 }
 }
 return {
 "@context": "https://schema.org",
 "@type": "BreadcrumbList",
 "itemListElement": breadcrumbItems
 };
 };
 const breadcrumbSchema = getBreadcrumbSchema();
 // Inserir todos os schemas
 const schemas: any[] = [
 localBusinessSchema,
 serviceSchema,
 websiteSchema,
 organizationSchema,
 breadcrumbSchema,
 ];
 // Adicionar FAQPage apenas se não estiver numa página cidade (evitar duplicação)
 if (shouldIncludeFAQ) {
 schemas.push(faqSchema);
 }
 // Adicionar o schema específico da cidade se aplicável
 const cityServiceSchema = getCityServiceSchema();
 if (cityServiceSchema) {
 schemas.push(cityServiceSchema);
 }
 schemas.forEach(schema => {
 const script = document.createElement('script');
 script.type = 'application/ld+json';
 script.text = JSON.stringify(schema);
 document.head.appendChild(script);
 });
 }, [config, location, getCurrentCity]);
 return null;
}
