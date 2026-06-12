import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getReminders } from "../api";

const STATUS_STYLES = {
  "Closing Soon": "bg-orange-100 text-orange-700",
  "Open":         "bg-green-100  text-green-700",
  "Upcoming":     "bg-blue-100   text-blue-700",
};

function SchemeCard({ scheme }) {
  return (
    <div className="bg-white rounded-xl shadow hover:shadow-md transition p-4 flex items-start justify-between gap-4 flex-wrap">
      <div className="flex-1 min-w-0">
        <div className="flex gap-2 items-center flex-wrap mb-1">
          <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${STATUS_STYLES[scheme.status] || "bg-gray-100 text-gray-500"}`}>
            {scheme.status}
          </span>
          <span className="text-xs text-gray-400">{scheme.scheme_type}</span>
        </div>
        <p className="text-sm font-semibold text-gray-800 leading-snug">{scheme.scheme_name}</p>
        <div className="flex gap-4 mt-1 text-xs text-gray-400 flex-wrap">
          {scheme.application_start_date && <span>Start: {scheme.application_start_date}</span>}
          {scheme.application_end_date   && <span>End: {scheme.application_end_date}</span>}
          {scheme.days_left !== null && scheme.days_left >= 0 && (
            <span className="font-medium text-orange-500">{scheme.days_left}d left</span>
          )}
        </div>
      </div>
      <Link
        to={`/scheme/${scheme.scheme_id}`}
        className="text-xs text-blue-700 border border-blue-300 px-3 py-1.5 rounded-lg hover:bg-blue-50 transition self-start whitespace-nowrap"
      >
        View Details
      </Link>
    </div>
  );
}

function Section({ title, emoji, schemes, emptyMsg }) {
  const [open, setOpen] = useState(true);
  if (!schemes?.length) return (
    <div className="mb-8">
      <h2 className="text-base font-semibold text-gray-600 mb-2">{emoji} {title}</h2>
      <p className="text-sm text-gray-400">{emptyMsg}</p>
    </div>
  );
  return (
    <div className="mb-8">
      <button
        onClick={() => setOpen((p) => !p)}
        className="flex items-center gap-2 mb-3 w-full text-left"
      >
        <h2 className="text-base font-semibold text-gray-700">{emoji} {title}</h2>
        <span className="text-xs bg-gray-200 text-gray-600 px-2 py-0.5 rounded-full">{schemes.length}</span>
        <span className="ml-auto text-gray-400 text-sm">{open ? "▲" : "▼"}</span>
      </button>
      {open && (
        <div className="grid gap-3">
          {schemes.map((s) => <SchemeCard key={s.scheme_id + s.scheme_name} scheme={s} />)}
        </div>
      )}
    </div>
  );
}

export default function Reminders() {
  const [data, setData]     = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError]     = useState("");

  useEffect(() => {
    getReminders()
      .then((r) => setData(r.data))
      .catch(() => setError("Could not load reminders. Is the backend running?"))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="text-center py-20 text-gray-400">Loading reminders…</div>;
  if (error)   return <div className="text-center py-20 text-red-500">{error}</div>;

  return (
    <div className="max-w-3xl mx-auto px-4 py-10">
      <h1 className="text-2xl font-bold text-blue-700 mb-1">Deadline Reminders</h1>
      <p className="text-gray-400 text-sm mb-8">As of {data.today} · {data.closed_count} schemes already closed</p>

      <Section title="Closing Soon"  emoji="⚠️"  schemes={data.closing_soon} emptyMsg="No schemes closing within 7 days." />
      <Section title="Open Now"      emoji="✅"  schemes={data.open_now}     emptyMsg="No currently open schemes found." />
      <Section title="Upcoming"      emoji="🔜"  schemes={data.upcoming}     emptyMsg="No upcoming schemes found." />
    </div>
  );
}
