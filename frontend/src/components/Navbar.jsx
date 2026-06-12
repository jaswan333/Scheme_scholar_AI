import { Link, useLocation } from "react-router-dom";

const links = [
  { to: "/",          label: "Home" },
  { to: "/profile",   label: "Check Eligibility" },
  { to: "/advisor",   label: "🤖 AI Advisor" },
  { to: "/reminders", label: "Reminders" },
];

export default function Navbar() {
  const { pathname } = useLocation();
  return (
    <nav className="bg-blue-700 shadow-md sticky top-0 z-50">
      <div className="max-w-6xl mx-auto px-4 py-3 flex items-center justify-between">
        <Link to="/" className="text-white font-bold text-lg tracking-tight">
          🎓 SchemeAssist
        </Link>
        <div className="flex gap-6">
          {links.map(({ to, label }) => (
            <Link
              key={to}
              to={to}
              className={`text-sm font-medium transition-colors ${
                pathname === to
                  ? "text-white underline underline-offset-4"
                  : "text-blue-200 hover:text-white"
              }`}
            >
              {label}
            </Link>
          ))}
        </div>
      </div>
    </nav>
  );
}
