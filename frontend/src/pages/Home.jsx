import { useEffect, useState, useRef } from "react";
import { Link, useNavigate } from "react-router-dom";
import { getSchemes, getSchemeById, searchSchemes } from "../api";

export default function Home() {
  const [total, setTotal]         = useState("...");
  const [query, setQuery]         = useState("");
  const [results, setResults]     = useState([]);
  const [searching, setSearching] = useState(false);
  const [searched, setSearched]   = useState(false);
  const debounceRef               = useRef(null);
  const navigate                  = useNavigate();

  useEffect(() => {
    getSchemes(1, 1)
      .then((r) => setTotal(r.data.total))
      .catch(() => setTotal("150+"));
  }, []);

  const handleSearch = (val) => {
    setQuery(val);
    clearTimeout(debounceRef.current);
    if (!val.trim()) { setResults([]); setSearched(false); return; }
    debounceRef.current = setTimeout(async () => {
      setSearching(true);
      try {
        const data = await searchSchemes(val.trim());
        setResults(data);
      } catch { setResults([]); }
      setSearched(true);
      setSearching(false);
    }, 400);
  };

  const features = [
    { icon: "🎯", title: "Profile Matching",    desc: "Enter your profile and instantly see schemes you qualify for." },
    { icon: "📊", title: "Match Scoring",       desc: "Every scheme is scored 0–100 so you know your best opportunities." },
    { icon: "🔔", title: "Deadline Reminders",  desc: "Never miss an application window — track open and closing dates." },
    { icon: "🤖", title: "AI Assistant",        desc: "Ask questions about any scheme in plain language (Phase 4)." },
  ];

  return (
    <div className="max-w-6xl mx-auto px-4 py-12">

      {/* Search */}
      <div className="max-w-2xl mx-auto mb-12">
        <div className="relative">
          <span className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-400 text-lg">🔍</span>
          <input
            type="text"
            value={query}
            onChange={(e) => handleSearch(e.target.value)}
            placeholder="Search by scheme name or ID (e.g. CS001)…"
            className="w-full pl-11 pr-4 py-3 border border-gray-300 rounded-xl shadow-sm text-sm focus:outline-none focus:ring-2 focus:ring-blue-400"
          />
          {searching && <span className="absolute right-4 top-1/2 -translate-y-1/2 text-gray-400 text-xs">Searching…</span>}
        </div>

        {/* Search Results */}
        {searched && (
          <div className="mt-3 bg-white rounded-xl shadow border border-gray-100 divide-y">
            {results.length === 0 ? (
              <p className="text-sm text-gray-500 px-4 py-3">No schemes found for "{query}".</p>
            ) : (
              results.map((s) => (
                <div
                  key={s.scheme_id}
                  onClick={() => navigate(`/scheme/${s.scheme_id}`)}
                  className="flex justify-between items-center px-4 py-3 hover:bg-blue-50 cursor-pointer transition"
                >
                  <div>
                    <p className="text-sm font-semibold text-gray-800">{s.scheme_name}</p>
                    <p className="text-xs text-gray-400">{s.scheme_id} · {s.scheme_type} · {s.state}</p>
                  </div>
                  <span className="text-blue-600 text-xs font-medium">View →</span>
                </div>
              ))
            )}
          </div>
        )}
      </div>

      {/* Hero */}
      <div className="text-center mb-16">
        <h1 className="text-4xl font-extrabold text-blue-700 mb-4">
          AI Scholarship &amp; Government Scheme Assistant
        </h1>
        <p className="text-gray-500 text-lg max-w-2xl mx-auto mb-8">
          Discover scholarships and government welfare schemes you are eligible
          for — matched intelligently to your profile.
        </p>
        <div className="flex justify-center gap-4 flex-wrap">
          <Link
            to="/profile"
            className="bg-blue-700 text-white px-8 py-3 rounded-lg font-semibold hover:bg-blue-800 transition"
          >
            Check My Eligibility →
          </Link>
          <Link
            to="/reminders"
            className="border border-blue-700 text-blue-700 px-8 py-3 rounded-lg font-semibold hover:bg-blue-50 transition"
          >
            View Deadlines
          </Link>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-6 mb-16 text-center">
        {[
          { value: total,  label: "Schemes in Database" },
          { value: "6+",   label: "Eligibility Criteria" },
          { value: "100%", label: "Free to Use" },
        ].map(({ value, label }) => (
          <div key={label} className="bg-white rounded-xl shadow p-6">
            <p className="text-4xl font-extrabold text-blue-700">{value}</p>
            <p className="text-gray-500 mt-1 text-sm">{label}</p>
          </div>
        ))}
      </div>

      {/* Features */}
      <h2 className="text-2xl font-bold text-gray-700 mb-6 text-center">How It Works</h2>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
        {features.map(({ icon, title, desc }) => (
          <div key={title} className="bg-white rounded-xl shadow p-6 hover:shadow-md transition">
            <div className="text-4xl mb-3">{icon}</div>
            <h3 className="font-semibold text-gray-800 mb-1">{title}</h3>
            <p className="text-gray-500 text-sm">{desc}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
