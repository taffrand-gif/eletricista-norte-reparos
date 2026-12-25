import React from 'react';
// Footer com navegação funcional e informações de contacto
import { useSite } from '@/contexts/SiteContext';
import { Phone, MapPin } from 'lucide-react';
// memo removed from 'react';
const footerBlogLinks = [
 { href: '/blog', text: 'Todos os artigos do blog' },
 { href: '/blog/aquecimento-eletrico-vs-gas', text: 'Aquecimento Elétrico vs Gás' },
 { href: '/blog/cabo-eletrico-seccoes', text: 'Cabo Elétrico: Secções' },
 { href: '/blog/classificacao-ip-casa-banho', text: 'Classificação IP em Casa de Banho' },
 { href: '/blog/conversar-e-redes-guia', text: 'Como Contactar a E-Redes' },
 { href: '/blog/diferencial-dispara-como-resolver', text: 'Diferencial Dispara: Causas e Testes' },
 { href: '/blog/domotica-casa-inteligente-guia', text: 'Domótica: Guia Completo' },
 { href: '/blog/eletricidade-chuveiro-perigo', text: 'Segurança Elétrica no Chuveiro' },
 { href: '/blog/humidade-instalacao-eletrica', text: 'Humidade e Instalação Elétrica' },
 { href: '/blog/instalacao-eletrica-casa-antiga-renovacao', text: 'Renovação Elétrica em Casas Antigas' },
 { href: '/blog/instalacao-led-sabrosa', text: 'Instalação de LED em Sabrosa' },
 { href: '/blog/instalacao-tomadas-braganca', text: 'Tomadas em Bragança' },
 { href: '/blog/instalacao-tomadas-lagoaca', text: 'Tomadas em Lagoaça' },
 { href: '/blog/instalacao-tomadas-murca', text: 'Tomadas em Murça' },
 { href: '/blog/instalacao-tomadas-ribeira-pena', text: 'Tomadas em Ribeira de Pena' },
 { href: '/blog/instalacao-tomadas-torre-moncorvo', text: 'Tomadas em Torre de Moncorvo' },
 { href: '/blog/instalacao-videoporteiro-macedo-cavaleiros', text: 'Videoporteiro em Macedo de Cavaleiros' },
 { href: '/blog/instalacao-videoporteiro-monforte-rio-livre', text: 'Videoporteiro em Monforte de Rio Livre' },
 { href: '/blog/instalacao-videoporteiro-montalegre', text: 'Videoporteiro em Montalegre' },
 { href: '/blog/instalacao-videoporteiro-regua', text: 'Videoporteiro em Peso da Régua' },
 { href: '/blog/instalacao-videoporteiro-santa-marta-penaguiao', text: 'Videoporteiro em Santa Marta de Penaguião' },
 { href: '/blog/luzes-piscam-em-casa-causas', text: 'Luzes Piscam em Casa: Causas' },
 { href: '/blog/problemas-eletricos-inverno-carrazeda-ansiaes', text: 'Problemas Elétricos no Inverno em Carrazeda de Ansiães' },
 { href: '/blog/quadro-eletrico-antigo-chaves-substituir', text: 'Quadro Elétrico Antigo em Chaves' },
 { href: '/blog/reparacao-quadro-eletrico-mogadouro', text: 'Reparação de Quadro Elétrico em Mogadouro' },
 { href: '/blog/tarifario-bi-horario-compensa', text: 'Tarifário Bi-Horário: Vale a Pena?' },
 { href: '/eletricista-barqueiros', text: 'Eletricista em Barqueiros' },
 { href: '/eletricista-queiriz', text: 'Eletricista em Queiriz' },
];
function Footer() {
 const { config } = useSite();
 const scrollToSection = (id: string) => {
 if (window.location.pathname !== '/') {
 window.location.href = `/#${id}`;
 return;
 }
 const element = document.getElementById(id);
 if (element) {
 element.scrollIntoView({ behavior: 'smooth' });
 }
 };
 return (
 <footer 
 className="text-white py-16"
 style={{ backgroundColor: config.colors.primaryDark }}
 >
 <div className="container">
 <div className="grid md:grid-cols-4 gap-8 mb-12">
 {/* Informação da empresa */}
 <div>
 <h3 className="text-2xl font-black mb-4">{config.name}</h3>
 <p className="text-gray-200 mb-4">
 {config.company.shortDescription}
 </p>
 <p className="text-gray-100 text-sm mb-4">
 Cobertura em {config.company.coverage}.
 </p>
 <p className="text-white text-sm font-bold italic border-l-2 border-white pl-3">
 "Orgulho Transmontano. Aqui para servir o Norte."
 </p>
 </div>
 {/* Serviços */}
 <div>
 <h4 className="text-lg font-black mb-4">Serviços</h4>
 <ul className="space-y-2 text-sm">
 <li><a href="/instalacao-eletrica-completa" className="text-gray-200 hover:text-white transition-colors">Instalação Elétrica</a></li>
 <li><a href="/quadros-eletricos" className="text-gray-200 hover:text-white transition-colors">Quadros Elétricos</a></li>
 <li><a href="/tomadas-interruptores" className="text-gray-200 hover:text-white transition-colors">Tomadas e Interruptores</a></li>
 <li><a href="/reparacao-avarias-eletricas" className="text-gray-200 hover:text-white transition-colors">Arranjo Avarias</a></li>
 <li><a href="/iluminacao" className="text-gray-200 hover:text-white transition-colors">Iluminação</a></li>
 </ul>
 </div>
 {/* Zonas */}
 <div>
 <h4 className="text-lg font-black mb-4">Zonas</h4>
 <ul className="space-y-2 text-sm">
 <li><a href="/eletricista-braganca" className="text-gray-200 hover:text-white transition-colors">Bragança</a></li>
 <li><a href="/eletricista-mirandela" className="text-gray-200 hover:text-white transition-colors">Mirandela</a></li>
 <li><a href="/eletricista-macedo-de-cavaleiros" className="text-gray-200 hover:text-white transition-colors">Trás-os-Montes</a></li>
 <li><a href="/eletricista-mogadouro" className="text-gray-200 hover:text-white transition-colors">Mogadouro</a></li>
 <li><a href="/eletricista-miranda-do-douro" className="text-gray-200 hover:text-white transition-colors">Miranda do Douro</a></li>
 <li><a href="/zonas" className="text-gray-200 hover:text-white transition-colors font-semibold">Ver todas →</a></li>
 </ul>
 </div>
 {/* Blog */}
 <div>
 <h4 className="text-lg font-black mb-4">Blog</h4>
 <ul className="space-y-2 text-sm">
 <li><a href="/blog/como-escolher-eletricista-certificado" className="text-gray-200 hover:text-white transition-colors">Como Escolher Eletricista</a></li>
 <li><a href="/blog/disjuntor-dispara-sempre-causas-solucoes" className="text-gray-200 hover:text-white transition-colors">Disjuntores Disparam</a></li>
 <li><a href="/termografia-eletrica" className="text-gray-200 hover:text-white transition-colors">Diagnóstico térmico elétrico</a></li>
 <li><a href="/blog" className="text-gray-200 hover:text-white transition-colors font-semibold">Ver todos →</a></li>
 </ul>
 </div>
 {/* Contacto */}
 <div>
 <h4 className="text-lg font-black mb-4">Contacto</h4>
 <ul className="space-y-4">
 <li className="flex items-start gap-3">
 <Phone className="w-5 h-5 mt-1 flex-shrink-0" />
 <div>
 <p className="font-bold">Telefone:</p>
 <a 
 href={`tel:+351${config.phone.replace(/\s/g, '')}`}
 className="text-gray-200 hover:text-white transition-colors"
 >
 {config.phone}
 </a>
 </div>
 </li>
 <li className="flex items-start gap-3">
 <MapPin className="w-5 h-5 mt-1 flex-shrink-0" />
 <div>
<p className="font-bold">Zona de Cobertura:</p>
 <p className="text-gray-200">Trás-os-Montes e Norte de Portugal</p>
 </div>
 </li>
 </ul>
 </div>
 </div>
 <nav aria-label="Guias e artigos do blog" className="border-t border-white/20 pt-8 mb-8">
 <h4 className="text-lg font-black mb-4">Guias e artigos do blog</h4>
 <ul className="grid sm:grid-cols-2 lg:grid-cols-3 gap-x-6 gap-y-2 text-sm">
 {footerBlogLinks.map((link) => (
 <li key={link.href}>
 <a href={link.href} className="text-gray-200 hover:text-white transition-colors">{link.text}</a>
 </li>
 ))}
 </ul>
 </nav>
 {/* Certificações e Garantias */}
 <div className="pt-8 border-t-2 border-white/20">
 <div className="text-center mb-6">
 <h4 className="text-lg font-bold mb-4">🏆 Certificações e Compromissos</h4>
 <div className="flex flex-wrap justify-center gap-6 items-center">
 {/* Badge */}
 <div className="bg-white/10 backdrop-blur-sm rounded-xl px-6 py-4 border-2 border-white/30 hover:bg-white/20 transition-all">
 <div className="text-2xl mb-2">⚡</div>
 <div className="text-sm font-bold text-white">Orçamento por Escrito</div>
 <div className="text-xs text-gray-100">Antes de qualquer intervenção</div>
 </div>
 {/* Badge Valores TTC */}
 <div className="bg-white/10 backdrop-blur-sm rounded-xl px-6 py-4 border-2 border-white/30 hover:bg-white/20 transition-all">
 <div className="text-2xl mb-2">📄</div>
 <div className="text-sm font-bold text-white">Valores TTC</div>
 <div className="text-xs text-gray-100">IVA incluído</div>
 </div>
 {/* Badge Fatura */}
 <div className="bg-white/10 backdrop-blur-sm rounded-xl px-6 py-4 border-2 border-white/30 hover:bg-white/20 transition-all">
 <div className="text-2xl mb-2">🛡️</div>
 <div className="text-sm font-bold text-white">Fatura com NIF</div>
 <div className="text-xs text-gray-100">Para cada intervenção</div>
 </div>
 {/* Badge Preços Transparentes */}
 <div className="bg-white/10 backdrop-blur-sm rounded-xl px-6 py-4 border-2 border-white/30 hover:bg-white/20 transition-all">
 <div className="text-2xl mb-2">💰</div>
 <div className="text-sm font-bold text-white">Preços Públicos</div>
 <div className="text-xs text-gray-100">100% Transparente</div>
 </div>
 {/* Badge Equipamento PRO */}
 <div className="bg-white/10 backdrop-blur-sm rounded-xl px-6 py-4 border-2 border-white/30 hover:bg-white/20 transition-all">
 <div className="text-2xl mb-2">🔧</div>
 <div className="text-sm font-bold text-white">Equipamento PRO</div>
 <div className="text-xs text-gray-100">€10.000+ investido</div>
 </div>
 </div>
 </div>
 </div>
 {/* Copyright */}
 <div className="pt-8 border-t-2 border-white/20 text-center text-gray-100 text-sm">
 © {new Date().getFullYear()} {config.name}. Todos os direitos reservados.
 <div className="mt-2 text-xs text-gray-200">
 Morada: Trás-os-Montes, Portugal
 </div>
 <div className="mt-3 text-xs text-gray-300">
 <strong>Outros serviços:</strong> Precisa de canalizador profissional? Visite <a href="https://canalizador-norte-reparos.pt" target="_blank" rel="noopener noreferrer" className="underline hover:text-white">canalizador-norte-reparos.pt</a>
 </div>
 <div className="mt-2 text-xs text-gray-300">
 <strong>Urgência imediata?</strong> <a href="https://eletricista-urgente.pt" target="_blank" rel="noopener noreferrer" className="underline hover:text-white">eletricista-urgente.pt</a> • <a href="https://canalizador-urgente.pt" target="_blank" rel="noopener noreferrer" className="underline hover:text-white">canalizador-urgente.pt</a>
 </div>
 <div className="mt-4 flex justify-center">
 <a target="_blank" href="https://www.zaask.pt/user/fbraganca204" rel="noopener noreferrer">
 <img src="https://www.zaask.pt/widget?user=1030479&widget=pro-since" alt="Perfil Zaask" loading="lazy" />
 </a>
 </div>
 </div>
 </div>
 </footer>
 );
}
export default React.memo(Footer);
