// Page SEO optimizada para "Eletricista Mirandela"
// 100% unique content, conforme políticas Google
import Header from '@/components/Header';
import Breadcrumbs from '@/components/Breadcrumbs';
import CidadesProximas from '@/components/CidadesProximas';
import Footer from '@/components/Footer';
import RelatedCities from '@/components/RelatedCities';
import SEOHead from '@/components/SEOHead';
import StructuredData from '@/components/StructuredData';
import { useSite } from '@/contexts/SiteContext';
import { businessInfo, getCityAddress } from '@/../../shared/napConfig';
import { getCidadesProximas } from '@/data/cidadesProximas';
import { useEffect } from 'react';
import FAQSection from '@/components/FAQSection';
import FreguesiasList from '@/components/FreguesiasList';
export default function Mirandela() {
 const { config } = useSite();
 // FAQ Mirandela (déclaré hors useEffect pour éviter TS2448/TS2454)
 const faqs = [
 {
 question: "Qual o custo de deslocação a Mirandela?",
 answer: "Confirmamos a deslocação por telefone. A disponibilidade é confirmada conforme a localização e a situação operacional.",
 },
 {
 question: "Fazem urgências Atendimento 24h/7d em Mirandela?",
 answer: "Confirmamos a deslocação por telefone. A disponibilidade é confirmada conforme a localização e a situação operacional.",
 },
 {
 question: "Fornecem diagnóstico elétrico em Mirandela?",
 answer: "Confirmamos a deslocação por telefone. A disponibilidade é confirmada conforme a localização e a situação operacional.",
 },
 ];
 useEffect(() => {
 document.title = "Eletricista em Mirandela · credenciado DGEG | Norte Reparos";

 // Optimized meta description
 let metaDescription = document.querySelector('meta[name="description"]');
 if (!metaDescription) {
 metaDescription = document.createElement('meta');
 metaDescription.setAttribute('name', 'description');
 document.head.appendChild(metaDescription);
 }
 metaDescription.setAttribute('content', 'Eletricista credenciado pela DGEG em Mirandela: avarias, quadros elétricos e instalações. Dias úteis (9h–18h): 70 €/h + 30 € de deslocação, IVA incluído. Orçamento por escrito antes de qualquer intervenção. Atendimento telefónico 24h/24: 932 321 892.');
 // SEO meta keywords
 let metaKeywords = document.querySelector('meta[name="keywords"]');
 if (!metaKeywords) {
 metaKeywords = document.createElement('meta');
 metaKeywords.setAttribute('name', 'keywords');
 document.head.appendChild(metaKeywords);
 }
 metaKeywords.setAttribute('content', 'eletricista 24h mirandela, eletricista Atendimento 24h/7d mirandela, eletricista mirandela, eletricista profissional mirandela, instalação elétrica mirandela, quadro elétrico mirandela, diagnóstico elétrico mirandela, arranjo elétrica mirandela, eletricista trás-os-montes');


 // Canonical URL
 let canonical = document.querySelector('link[rel="canonical"]');
 if (!canonical) {
 canonical = document.createElement('link');
 canonical.setAttribute('rel', 'canonical');
 document.head.appendChild(canonical);
 }
 canonical.setAttribute('href', 'https://eletricista-norte-reparos.pt/eletricista-mirandela');

 // Schema.org LocalBusiness para Mirandela
 const schemaScript = document.createElement('script');
 schemaScript.type = 'application/ld+json';
 schemaScript.text = JSON.stringify({
 "@context": "https://schema.org",
 "@type": "LocalBusiness",
 "name": "Eletricista Profissional — Eletricista em Mirandela",
 "image": "/images-optimized/hero/hero-electrician-portugal.jpg",
 "description": "Eletricista profissional em Mirandela, Trás-os-Montes. Instalação, arranjo e reparação elétrica para agricultura e indústria.",
 "address": getCityAddress('mirandela'),
 "geo": {
 "@type": "GeoCoordinates",
 "latitude": "41.4872",
 "longitude": "-7.1869"
 },
 "telephone": businessInfo.phone,
 "openingHours": "Mo-Su 00:00-23:59",
 "priceRange":"€€",
 "areaServed": {
 "@type": "City",
 "name": "Mirandela"
 },
 "serviceArea": {
 "@type": "GeoCircle",
 "geoMidpoint": {
 "@type": "GeoCoordinates",
 "latitude": "41.4872",
 "longitude": "-7.1869"
 },
 "geoRadius": "15000"
 },
 "sameAs": [
 `https://wa.me/${businessInfo.whatsapp}?text=${encodeURIComponent("Olá, preciso de um eletricista em Trás-os-Montes. Podem dar-me um orçamento?")}`
 ]
 });
 document.head.appendChild(schemaScript);
 // FAQ Schema
 const faqSchema = document.createElement('script');
 faqSchema.type = 'application/ld+json';
 faqSchema.setAttribute('data-faq-schema', 'true');
 faqSchema.text = JSON.stringify({
 "@context": "https://schema.org",
 "@type": "FAQPage",
 "mainEntity": faqs.map(faq => ({
 "@type": "Question",
 "name": faq.question,
 "acceptedAnswer": {
 "@type": "Answer",
 "text": faq.answer
 }
 }))
 });
 document.head.appendChild(faqSchema);

  return () => {
  document.head.removeChild(schemaScript);
 document.head.removeChild(faqSchema);
 };
 }, [config]);
 const cidadesProximas = getCidadesProximas('mirandela');
 return (
 <>
 <SEOHead />
 <StructuredData />

 <Header />

 <main className="min-h-screen bg-gradient-to-b from-white to-gray-50">
 {/* Hero section específica de Mirandela */}
 <section className="bg-gradient-to-r from-amber-600 to-amber-800 text-white py-16">
 <div className="container mx-auto px-4">
 <div className="max-w-4xl">
 <Breadcrumbs items={[
 { label: 'Eletricista', href: '/' },
 { label: 'Trás-os-Montes', href: '/tras-os-montes' },
 { label: 'Mirandela', href: '/eletricista-mirandela' }
 ]} />
<h1 className="text-4xl md:text-5xl font-bold mb-6">
 Eletricista Profissional em <span className="text-blue-900">Mirandela</span>
 </h1>

 <p className="text-xl mb-8">
 Serviços de eletricista em Mirandela e arredores.
 Especialistas em instalações para agricultura, indústria alimentar e olivicultura.
 </p>

 <div className="flex flex-col sm:flex-row gap-4">
 <a
 href={`tel:${businessInfo.phone}`}
 className="bg-white text-amber-700 hover:bg-gray-100 font-bold px-8 py-4 rounded-lg text-lg transition-colors"
 >
 📞 Eletricista Mirandela: {businessInfo.phoneFormatted}
 </a>
 <a
 href={`https://wa.me/${businessInfo.whatsapp}?text=Olá, preciso de um eletricista em Mirandela`}
 target="_blank"
 rel="noopener noreferrer"
 className="bg-blue-900 hover:bg-blue-800 text-white font-bold px-8 py-4 rounded-lg text-lg transition-colors"
 >
 💬 WhatsApp para Mirandela
 </a>
 </div>
 </div>
 </div>
 </section>
 {/* Conteúdo específico de Mirandela */}
 <section className="py-16">
 <div className="container mx-auto px-4">
 <div className="grid grid-cols-1 lg:grid-cols-2 gap-12">
 <div>
 <h2 className="text-3xl font-bold text-gray-900 mb-6">
 Especialistas em Eletricidade para a Economia Local
 </h2>

 <div className="space-y-6">
 <div className="bg-white p-6 rounded-xl shadow-lg border border-amber-100">
 <h3 className="text-xl font-bold text-gray-900 mb-3 flex items-center gap-3">
 <span className="text-amber-600">🌳</span>
 Instalações para Agricultura e Olivais
 </h3>
 <p className="text-gray-600">
 Mirandela é conhecida pela sua produção de azeite. Especializamo-nos em:
 sistemas elétricos para lagares de azeite, iluminação para armazéns agrícolas,
 e infraestrutura para irrigação automatizada nos olivais da região.
 </p>
 </div>

 <div className="bg-white p-6 rounded-xl shadow-lg border border-amber-100">
 <h3 className="text-xl font-bold text-gray-900 mb-3 flex items-center gap-3">
 <span className="text-amber-600">🏭</span>
 Soluções para Indústria Alimentar
 </h3>
 <p className="text-gray-600">
 Trabalhamos com empresas de transformação alimentar da região.
 Instalações elétricas para matadouros, fábricas de enchidos,
 e unidades de processamento de produtos locais,
 sempre cumprindo normas de higiene e segurança alimentar.
 </p>
 </div>
 </div>
 </div>

 <div>
 <div className="bg-gradient-to-br from-amber-50 to-white rounded-2xl p-8 shadow-xl border border-amber-200">
 <h3 className="text-2xl font-bold text-gray-900 mb-6">
 Cobertura em <span className="text-amber-600">Mirandela</span>
 </h3>

 <div className="grid grid-cols-2 gap-4 mb-8">
 {[
 'Centro Histórico', 'Zona Industrial', 'Bairro da Estação',
 'Urbanização do Pinheiro', 'Bairro São Sebastião',
 'Av. Nossa Senhora do Amparo', 'Zona de Lagares',
 'Área Agrícola Norte', 'Bairro da Ponte', 'Av. 25 de Abril'
 ].map((area) => (
 <div key={area} className="flex items-center gap-2 text-gray-700">
 <span className="text-amber-600">📍</span>
 <span>{area}</span>
 </div>
 ))}
 </div>

 <div className="bg-blue-50 p-6 rounded-xl border border-blue-200">
 <h4 className="text-lg font-bold text-gray-900 mb-3">
 🏭 Serviços para Setores Locais
 </h4>
 <ul className="space-y-2 text-gray-600">
 <li className="flex items-center justify-between">
 <span>Lagares de azeite</span>
 <span className="font-bold text-amber-600">Especialidade</span>
 </li>
 <li className="flex items-center justify-between">
 <span>Indústria alimentar</span>
 <span className="font-bold text-amber-600">Experiência</span>
 </li>
 <li className="flex items-center justify-between">
 <span>Propriedades rurais</span>
 <span className="font-bold text-amber-600">Frequentemente</span>
 </li>
 </ul>
 </div>
 </div>
 </div>
 </div>
 </div>
 </section>
 {/* FAQ específica de Mirandela */}
 <section className="py-16 bg-gray-50">
 <div className="container mx-auto px-4">
 <h2 className="text-3xl font-bold text-center text-gray-900 mb-12">
 Perguntas sobre <span className="text-amber-600">Eletricista em Mirandela</span>
 </h2>

 <div className="max-w-3xl mx-auto space-y-6">
 <div className="bg-white p-6 rounded-xl shadow-md">
 <h3 className="text-xl font-bold text-gray-900 mb-3">
 Quais as especificidades para lagares de azeite?
 </h3>
 <p className="text-gray-600">
 Utilizamos motores de alta eficiência para prensas, sistemas de
 controlo de temperatura para armazenamento, e iluminação específica
 para áreas de processamento. Todos os materiais são resistentes
 a ambientes com óleos e humidade elevada.
 </p>
 </div>

 <div className="bg-white p-6 rounded-xl shadow-md">
 <h3 className="text-xl font-bold text-gray-900 mb-3">
 Trabalham em propriedades rurais da região de Mirandela?
 </h3>
 <p className="text-gray-600">
 Sim, atendemos quintas, herdades e explorações agrícolas em todo
 o concelho. Especializamo-nos em sistemas de bombeamento para
 irrigação, iluminação de estradas rurais, e infraestrutura
 elétrica para armazéns agrícolas e estábulos.
 </p>
 </div>

 <div className="bg-white p-6 rounded-xl shadow-md">
 <h3 className="text-xl font-bold text-gray-900 mb-3">
 Como lidam com a sazonalidade da produção de azeite?
 </h3>
 <p className="text-gray-600">
 Realizamos manutenção preventiva antes da campanha de azeitona,
 intervenções de urgência 24h durante o período de laboração dos
 lagares, e projetos de renovação durante os meses de menor atividade.
 Trabalhamos em coordenação com os calendários agrícolas.
 </p>
 </div>
 </div>
 </div>
 </section>
 {/* CTA final */}
 <section className="py-16 bg-gradient-to-r from-blue-900 to-amber-700 text-white">
 <div className="container mx-auto px-4 text-center">
 <h2 className="text-3xl font-bold mb-6">
 Eletricista em <span className="text-amber-300">Mirandela</span> - Conhecemos a Região
 </h2>
 <p className="text-xl mb-8 max-w-2xl mx-auto">
 Conhecemos as necessidades elétricas da economia local de Mirandela.
 Desde a agricultura tradicional até à indústria moderna.
 </p>

 <div className="flex flex-col sm:flex-row gap-6 justify-center items-center mb-8">
 <a
 href={`tel:${businessInfo.phone}`}
 className="bg-white text-amber-700 hover:bg-gray-100 font-bold px-8 py-4 rounded-lg text-lg transition-colors"
 >
 📞 {businessInfo.phoneFormatted} (Mirandela)
 </a>
 <a
 href={`https://wa.me/${businessInfo.whatsapp}?text=Olá, preciso de um eletricista em Mirandela`}
 target="_blank"
 rel="noopener noreferrer"
 className="bg-amber-600 hover:bg-amber-500 text-white font-bold px-8 py-4 rounded-lg text-lg transition-colors"
 >
 💬 WhatsApp para Mirandela
 </a>
 </div>

 <p className="text-amber-200">
 🌳 <strong>Especialistas em agricultura</strong> • 🏭 <strong>Indústria alimentar</strong> • ⏱️ <strong>Calendário agrícola</strong>
 </p>

 {/* Cross-link subtil */}
 <div className="mt-12 p-4 bg-white/20 rounded-xl max-w-md mx-auto">
 <p className="text-lg">
 💧 <strong>Precisa de um canalizador em Mirandela?</strong> Recomendamos:{' '}
 <a href="https://canalizador-norte-reparos.pt/canalizador-mirandela" className="underline font-bold">
 canalizador-norte-reparos.pt
 </a>
 </p>
 </div>
 </div>
 </section>
 {/* Related Cities - Maillage interno SEO */}

 <section className="py-16">
 <div className="container max-w-4xl">
 <h2 className="text-3xl font-black text-center mb-12">Perguntas Frequentes - Mirandela</h2>
 <FAQSection faqs={faqs} />
 </div>
 </section>
 {/* Cidades Próximas - Internal Linking */}
      <FreguesiasList concelho="Mirandela" />
 <CidadesProximas
 currentCity="Mirandela"
 cidades={cidadesProximas}
 serviceType="eletricista"
 />

 <RelatedCities
 currentCity="Mirandela"
 currentCitySlug="eletricista-mirandela"
 />
 </main>

 <Footer />
</>
 );
}
