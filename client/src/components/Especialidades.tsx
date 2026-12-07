import { ShieldCheck, FileCheck2, BatteryCharging, CircuitBoard, Thermometer, Wrench, ArrowRight } from 'lucide-react';

const items = [
  {
    title: 'DGEG / TRIESP 90062',
    text: 'Eletricista credenciado pela DGEG — Técnico Responsável de Instalações Elétricas, TRIESP n.º 90062. Execução em Baixa Tensão até 41,4 kVA.',
    href: '/eletricista-certificado-dgeg',
    icon: ShieldCheck,
    linkLabel: 'Ver credenciação',
  },
  {
    title: 'Ficha eletrotécnica e termos',
    text: 'Ficha eletrotécnica e Termos de responsabilidade: a partir de 350 € TTC, sob orçamento conforme o caso.',
    href: '/ficha-eletrotecnica',
    icon: FileCheck2,
    linkLabel: 'Ver ficha eletrotécnica',
  },
  {
    title: 'Carregadores VE (wallbox)',
    text: 'Instalação de carregadores para veículos elétricos, com dimensionamento da potência, proteção diferencial e verificação da instalação.',
    href: '/carregador-veiculo-eletrico',
    icon: BatteryCharging,
    linkLabel: 'Ver wallbox',
  },
  {
    title: 'Quadros e proteções',
    text: 'Substituição e modernização de quadros elétricos, proteções diferenciais e ligação à terra, com levantamento prévio.',
    href: '/quadros-eletricos',
    icon: CircuitBoard,
    linkLabel: 'Ver quadros',
  },
  {
    title: 'Diagnóstico térmico',
    text: 'Diagnóstico com câmara térmica FLIR e equipamento Fluke para localizar pontos quentes e sobrecargas.',
    href: '/termografia-eletrica',
    icon: Thermometer,
    linkLabel: 'Ver diagnóstico térmico',
  },
  {
    title: 'Avarias e urgências',
    text: 'Diagnóstico e reparação de avarias elétricas. Para urgências, use o serviço dedicado em eletricista-urgente.pt.',
    href: '/avarias-urgentes',
    icon: Wrench,
    linkLabel: 'Ver avarias',
    external: 'https://eletricista-urgente.pt',
  },
];

export default function Especialidades() {
  return (
    <section className="py-20 bg-gray-50" id="especialidades">
      <div className="container mx-auto px-4">
        <div className="text-center mb-12">
          <h2 className="text-4xl font-bold text-gray-900 mb-4">Especialidades elétricas</h2>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Instalação, certificação e diagnóstico para casas, quintas e espaços comerciais.
            Orçamento por escrito antes de cada intervenção.
          </p>
        </div>
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {items.map((item) => {
            const Icon = item.icon;
            return (
              <div key={item.title} className="bg-white rounded-xl border border-gray-200 p-6 flex flex-col">
                <div className="w-12 h-12 bg-orange-100 rounded-lg flex items-center justify-center mb-4">
                  <Icon className="w-6 h-6 text-orange-600" aria-hidden="true" />
                </div>
                <h3 className="text-xl font-bold text-gray-900 mb-2">{item.title}</h3>
                <p className="text-gray-600 flex-1">{item.text}</p>
                <a href={item.href} className="inline-flex items-center gap-2 mt-4 font-bold text-orange-600 hover:text-orange-700">
                  {item.linkLabel}
                  <ArrowRight className="w-4 h-4" aria-hidden="true" />
                </a>
                {item.external && (
                  <a href={item.external} className="inline-flex items-center gap-2 mt-2 text-sm font-semibold text-blue-700 hover:text-blue-800">
                    Urgências: eletricista-urgente.pt
                    <ArrowRight className="w-4 h-4" aria-hidden="true" />
                  </a>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
