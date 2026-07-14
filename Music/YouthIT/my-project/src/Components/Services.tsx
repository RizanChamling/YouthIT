import {
  Mic2,
  Music2,
  Radio,
  Disc3,
  Headphones,
  Guitar,
  ArrowRight,
} from "lucide-react";

const services = [
  {
    title: "Music Production",
    icon: Music2,
    description:
      "Professional music production with industry-standard equipment and experienced producers.",
    color: "from-pink-500 to-purple-600",
  },
  {
    title: "Recording Studio",
    icon: Mic2,
    description:
      "State-of-the-art recording rooms designed for vocals, instruments, podcasts, and bands.",
    color: "from-cyan-500 to-blue-600",
  },
  {
    title: "Mixing & Mastering",
    icon: Headphones,
    description:
      "Crystal-clear mixes and loud, polished masters ready for Spotify, Apple Music, and YouTube.",
    color: "from-orange-500 to-red-500",
  },
  {
    title: "Live Sound",
    icon: Radio,
    description:
      "Professional PA systems, FOH engineers, and event audio management for concerts.",
    color: "from-green-500 to-emerald-600",
  },
  {
    title: "Music Distribution",
    icon: Disc3,
    description:
      "Release your music worldwide across 150+ streaming platforms with detailed analytics.",
    color: "from-yellow-500 to-orange-500",
  },
  {
    title: "Instrument Sessions",
    icon: Guitar,
    description:
      "Hire session musicians including guitarists, drummers, keyboardists, and vocalists.",
    color: "from-indigo-500 to-violet-600",
  },
];

export default function Services() {
  return (
    <section
      id="services"
      className="bg-[#090909] py-24 text-white"
    >
      <div className="mx-auto max-w-7xl px-6">
        <div className="text-center">
          <p className="font-semibold uppercase tracking-[6px] text-pink-500">
            What We Do
          </p>

          <h2 className="mt-4 text-5xl font-bold">
            Premium Music Services
          </h2>

          <p className="mx-auto mt-6 max-w-3xl text-lg text-gray-400">
            We help artists, creators, and businesses create exceptional
            sound experiences from recording to worldwide distribution.
          </p>
        </div>

        <div className="mt-16 grid gap-8 md:grid-cols-2 xl:grid-cols-3">
          {services.map((service) => {
            const Icon = service.icon;

            return (
              <div
                key={service.title}
                className="group rounded-3xl border border-white/10 bg-white/5 p-8 backdrop-blur-lg transition duration-300 hover:-translate-y-2 hover:border-pink-500/40 hover:bg-white/10"
              >
                <div
                  className={`mb-8 flex h-20 w-20 items-center justify-center rounded-2xl bg-gradient-to-r ${service.color}`}
                >
                  <Icon className="h-10 w-10 text-white" />
                </div>

                <h3 className="mb-4 text-2xl font-bold">
                  {service.title}
                </h3>

                <p className="mb-8 leading-7 text-gray-400">
                  {service.description}
                </p>

                <button className="flex items-center gap-2 font-semibold text-pink-400 transition group-hover:gap-4">
                  Learn More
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

