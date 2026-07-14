import {
  Music,
  Headphones,
  Disc3,
  Mic2,
  Guitar,
  Radio,
  ArrowRight,
} from "lucide-react";

const products = [
  {
    title: "Premium Beats",
    icon: Music,
    price: "$49",
    description:
      "High-quality exclusive beats for artists, content creators, and filmmakers.",
    color: "from-pink-500 to-purple-600",
  },
  {
    title: "Studio Headphones",
    icon: Headphones,
    price: "$199",
    description:
      "Professional monitoring headphones with crystal-clear sound quality.",
    color: "from-cyan-500 to-blue-600",
  },
  {
    title: "Music Albums",
    icon: Disc3,
    price: "$15",
    description:
      "Exclusive albums and soundtracks produced by our award-winning team.",
    color: "from-orange-500 to-red-500",
  },
  {
    title: "Microphones",
    icon: Mic2,
    price: "$299",
    description:
      "Industry-standard condenser microphones for studio recording.",
    color: "from-green-500 to-emerald-600",
  },
  {
    title: "Guitars",
    icon: Guitar,
    price: "$499",
    description:
      "Premium acoustic and electric guitars for professionals.",
    color: "from-yellow-500 to-orange-500",
  },
  {
    title: "Audio Equipment",
    icon: Radio,
    price: "$799",
    description:
      "Mixers, speakers, amplifiers, and professional audio accessories.",
    color: "from-indigo-500 to-violet-600",
  },
];

export default function Products() {
  return (
    <section
      id="products"
      className="bg-black py-24 text-white"
    >
      <div className="mx-auto max-w-7xl px-6">
        <div className="text-center">
          <p className="font-semibold uppercase tracking-[6px] text-pink-500">
            Our Products
          </p>

          <h2 className="mt-4 text-5xl font-bold">
            Professional Music Gear
          </h2>

          <p className="mx-auto mt-6 max-w-3xl text-lg text-gray-400">
            Explore premium music equipment, beats, albums, and studio
            essentials for every artist.
          </p>
        </div>

        <div className="mt-16 grid gap-8 md:grid-cols-2 xl:grid-cols-3">
          {products.map((product) => {
            const Icon = product.icon;

            return (
              <div
                key={product.title}
                className="group rounded-3xl border border-white/10 bg-white/5 p-8 backdrop-blur-lg transition duration-300 hover:-translate-y-2 hover:border-pink-500/40 hover:bg-white/10"
              >
                <div
                  className={`mb-8 flex h-20 w-20 items-center justify-center rounded-2xl bg-gradient-to-r ${product.color}`}
                >
                  <Icon className="h-10 w-10 text-white" />
                </div>

                <h3 className="text-2xl font-bold">
                  {product.title}
                </h3>

                <p className="mt-2 text-3xl font-bold text-pink-400">
                  {product.price}
                </p>

                <p className="mt-4 mb-8 leading-7 text-gray-400">
                  {product.description}
                </p>

                <button className="flex items-center gap-2 font-semibold text-pink-400 transition group-hover:gap-4">
                  Buy Now
                  <ArrowRight size={18} />
                </button>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}