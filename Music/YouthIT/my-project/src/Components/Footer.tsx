import { Music2 } from "lucide-react";

export default function Footer() {
  return (
    <footer className="bg-[#090909] border-t border-white/10 text-white">
      <div className="max-w-7xl mx-auto px-6 py-16 grid md:grid-cols-3 gap-10">
        
        {/* Logo */}
        <div>
          <div className="flex items-center gap-2">
            <Music2 className="text-pink-500" size={32} />
            <h2 className="text-2xl font-bold">Music Studio</h2>
          </div>

          <p className="mt-4 text-gray-400">
            Professional music production, recording, mixing, mastering,
            and worldwide music distribution.
          </p>
        </div>

        {/* Quick Links */}
        <div>
          <h3 className="text-xl font-semibold mb-4">Quick Links</h3>

          <ul className="space-y-3 text-gray-400">
            <li>
              <a href="#">Home</a>
            </li>

            <li>
              <a href="#services">Services</a>
            </li>

            <li>
              <a href="#products">Products</a>
            </li>

            <li>
              <a href="#">Contact</a>
            </li>
          </ul>
        </div>

        {/* Contact */}
        <div>
          <h3 className="text-xl font-semibold mb-4">Contact Us</h3>

          <p className="text-gray-400">📧 info@musicstudio.com</p>

          <p className="text-gray-400 mt-2">📞 +1 (234) 567-890</p>

          <p className="text-gray-400 mt-2">
            📍 New York, USA
          </p>
        </div>
      </div>

      <div className="border-t border-white/10 py-5 text-center text-gray-500">
        © {new Date().getFullYear()} Music Studio. All Rights Reserved.
      </div>
    </footer>
  );
}