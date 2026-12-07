// Bandeau de confiance (badges factuels, sans compteur chiffré)
import { useSite } from '@/contexts/SiteContext';
const trustItems = [
 { icon: '🕐', label: 'Disponível Atendimento 24h/7d' },
 { icon: '💰', label: 'Orçamento por Escrito' },
 { icon: '✅', label: 'Garantia de Serviço' },
 { icon: '📍', label: 'Toda Trás-os-Montes' },
];
export default function TrustBanner() {
 const { config } = useSite();
 return (
 <section
 className="py-8 border-y border-gray-100"
 style={{ backgroundColor: `${config.colors.primary}08` }}
 aria-label="Indicadores de confiança"
 >
 <div className="container mx-auto px-4">
 {/* Trust badges */}
 <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
 {trustItems.map((item, i) => (
 <div
 key={i}
 className="flex items-center gap-3 justify-center p-3 rounded-lg bg-white shadow-sm border border-gray-50 group hover:shadow-md transition-shadow duration-300"
 >
 <span className="text-2xl group-hover:scale-110 transition-transform duration-300" role="img" aria-hidden="true">
 {item.icon}
 </span>
 <span className="text-sm font-semibold text-gray-700">{item.label}</span>
 </div>
 ))}
 </div>
 </div>
 </section>
 );
}
