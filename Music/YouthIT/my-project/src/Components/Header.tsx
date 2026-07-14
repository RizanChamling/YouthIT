import { useEffect, useState } from "react";
import {
  Menu,
  X,
  Music2,
  Headphones,
  ArrowRight,
} from "lucide-react";

const navLinks = [
  { name: "Home", href: "#home" },
  { name: "Services", href: "#services" },
  { name: "Products", href: "#products" },
  { name: "Artists", href: "#artists" },
  { name: "Contact", href: "#contact" },
];

export default function Header() {
  const [mobileOpen, setMobileOpen] = useState(false);
  const [active, setActive] = useState("Home");
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const handleScroll = () => {
      setScrolled(window.scrollY > 30);

      const sections = navLinks.map((link) => ({
        id: link.name,
        element: document.querySelector(link.href),
      }));

      sections.forEach((section) => {
        if (!section.element) return;

        const rect = section.element.getBoundingClientRect();

        if (rect.top <= 120 && rect.bottom >= 120) {
          setActive(section.id);
        }
      });
    };

    window.addEventListener("scroll", handleScroll);

    return () => window.removeEventListener("scroll", handleScroll);
  }, []);

  return (
    <header
      className={`fixed top-0 z-50 w-full transition-all duration-500 ${
        scrolled
          ? "bg-black/70 backdrop-blur-xl border-b border-white/10 shadow-lg"
          : "bg-transparent"
      }`}
    >
      <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-5">

        {/* Logo */}

        <a
          href="#home"
          className="group flex items-center gap-3"
        >
          <div className="rounded-full bg-gradient-to-r from-pink-500 to-purple-600 p-3 transition group-hover:rotate-12">
            <Music2 size={22} className="text-white" />
          </div>

          <div>
            <h1 className="text-xl font-bold text-white">
              Harmonic
            </h1>

            <p className="text-xs tracking-[4px] uppercase text-pink-400">
              Music Studio
            </p>
          </div>
        </a>

        {/* Desktop */}

        <nav className="hidden gap-10 lg:flex">
          {navLinks.map((link) => (
            <a
              key={link.name}
              href={link.href}
              className={`relative transition ${
                active === link.name
                  ? "text-pink-500"
                  : "text-gray-300 hover:text-white"
              }`}
            >
              {link.name}

              {active === link.name && (
                <span className="absolute left-0 -bottom-2 h-[2px] w-full bg-pink-500 rounded-full" />
              )}
            </a>
          ))}
        </nav>

        {/* CTA */}

        <div className="hidden lg:flex">
          <button className="group flex items-center gap-2 rounded-full bg-gradient-to-r from-pink-500 to-purple-600 px-6 py-3 font-semibold text-white transition hover:scale-105 hover:shadow-xl hover:shadow-pink-500/30">
            <Headphones size={18} />

            Book Studio

            <ArrowRight
              size={18}
              className="transition group-hover:translate-x-1"
            />
          </button>
        </div>

        {/* Mobile */}

        <button
          onClick={() => setMobileOpen(!mobileOpen)}
          className="text-white lg:hidden"
        >
          {mobileOpen ? (
            <X size={30} />
          ) : (
            <Menu size={30} />
          )}
        </button>
      </div>

      {/* Mobile Menu */}

      <div
        className={`overflow-hidden transition-all duration-500 lg:hidden ${
          mobileOpen ? "max-h-screen" : "max-h-0"
        }`}
      >
        <div className="border-t border-white/10 bg-black/90 backdrop-blur-xl px-6 py-6">
          <div className="flex flex-col gap-6">
            {navLinks.map((link) => (
              <a
                key={link.name}
                href={link.href}
                onClick={() => setMobileOpen(false)}
                className={`text-lg transition ${
                  active === link.name
                    ? "text-pink-500"
                    : "text-gray-300 hover:text-white"
                }`}
              >
                {link.name}
              </a>
            ))}

            <button className="mt-2 rounded-full bg-gradient-to-r from-pink-500 to-purple-600 py-3 font-semibold text-white">
              Book Studio
            </button>
          </div>
        </div>
      </div>
    </header>
  );
}