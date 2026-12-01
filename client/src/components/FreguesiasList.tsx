import { FREGUESIAS_BY_CONCELHO } from '@/data/freguesias';
import { MapPin, ArrowRight } from 'lucide-react';

type Props = {
  concelho: string;
};

export default function FreguesiasList({ concelho }: Props) {
  const data = FREGUESIAS_BY_CONCELHO[concelho];
  if (!data) return null;

  return (
    <section className="py-14 bg-white" id="freguesias-servidas">
      <div className="container max-w-5xl">
        <div className="flex items-center gap-3 mb-4">
          <MapPin className="w-7 h-7 text-orange-500" aria-hidden="true" />
          <h2 className="text-3xl font-black text-gray-900">
            Freguesias servidas em {concelho}
          </h2>
        </div>
        <p className="text-gray-700 mb-6 max-w-3xl">
          A Norte Reparos cobre o concelho de {concelho} e as suas {data.freguesias.length} freguesias.
          A disponibilidade é confirmada conforme a localização e a situação operacional.
          Quando existe uma página dedicada à freguesia, o nome abre essa página.
        </p>
        <ul className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-x-6 gap-y-2">
          {data.freguesias.map((freguesia) => (
            <li key={freguesia.name} className="text-gray-800">
              {freguesia.page ? (
                <a
                  href={freguesia.page}
                  className="hover:text-orange-600 hover:underline underline-offset-4"
                >
                  {freguesia.name}
                </a>
              ) : (
                <span>{freguesia.name}</span>
              )}
            </li>
          ))}
        </ul>
        <a
          href={data.page}
          className="inline-flex items-center gap-2 mt-8 font-bold text-orange-600 hover:text-orange-700"
        >
          Ver página do concelho de {concelho}
          <ArrowRight className="w-4 h-4" aria-hidden="true" />
        </a>
      </div>
    </section>
  );
}
