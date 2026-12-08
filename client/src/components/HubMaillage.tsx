import hub from '@/data/hub-maillage.json';

type HubLink = { href: string; text: string };

// Carte de maillage générée depuis le sitemap (~/agents/maillage/gen_hub.py -> client/src/data/hub-maillage.json).
// Liens <a href> simples : chaque URL du sitemap est à un clic de /zonas (profondeur 2 depuis l'accueil).
// Les articles du blog sont listés sur /blog/ (scripts/inject_hub_static.py), pas ici.
const linkList = (links: HubLink[]) => (
  <ul className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-x-6 gap-y-1 text-sm">
    {links.map((l) => (
      <li key={l.href}>
        <a href={l.href} className="text-gray-700 hover:text-[#FF6B35] underline-offset-2 hover:underline">
          {l.text}
        </a>
      </li>
    ))}
  </ul>
);

export default function HubMaillage() {
  return (
    <section className="py-12 border-t border-gray-200" aria-label="Todas as páginas por concelho e serviço">
      <div className="container mx-auto px-4">
        <div className="max-w-6xl mx-auto">
          <h2 className="text-3xl font-bold text-gray-900 mb-6">Serviços por distrito e concelho</h2>
          {hub.districts.map((d) => (
            <div key={d.name} className="mb-8">
              <h3 className="text-2xl font-semibold text-gray-900 mb-3">Distrito de {d.name}</h3>
              {d.concelhos.map((c) => (
                <div key={c.slug} className="mb-4">
                  <h4 className="font-semibold text-gray-800 mb-1">{c.name}</h4>
                  {linkList(c.links)}
                </div>
              ))}
            </div>
          ))}
          {hub.groups
            .filter((g) => g.title !== 'Artigos do blog')
            .map((g) => (
              <div key={g.title} className="mb-8">
                <h3 className="text-2xl font-semibold text-gray-900 mb-3">{g.title}</h3>
                {linkList(g.links)}
              </div>
            ))}
        </div>
      </div>
    </section>
  );
}
