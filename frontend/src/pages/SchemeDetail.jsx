import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { getSchemeById } from "../api";
import ChatPanel from "../components/ChatPanel";

export default function SchemeDetail() {
  const { id }       = useParams();
  const navigate     = useNavigate();
  const [scheme, setScheme] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError]     = useState("");

  useEffect(() => {
    getSchemeById(id)
      .then((r) => setScheme(r.data))
      .catch((e) => setError(e.response?.status === 404 ? "Scheme not found." : "Failed to load scheme."))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) return <div className="text-center py-20 text-gray-400">Loading…</div>;
  if (error)   return <div className="text-center py-20 text-red-500">{error}</div>;

  const Row = ({ label, value }) =>
    value ? (
      <div className="grid grid-cols-3 gap-4 py-3 border-b border-gray-100 last:border-0">
        <dt className="text-sm text-gray-500 font-medium">{label}</dt>
        <dd className="col-span-2 text-sm text-gray-800">{value}</dd>
      </div>
    ) : null;

  const statusColor =
    scheme.status === "Open"     ? "bg-green-100 text-green-700" :
    scheme.status === "Upcoming" ? "bg-yellow-100 text-yellow-700" :
                                   "bg-red-100 text-red-600";

  return (
    <div className="max-w-3xl mx-auto px-4 py-10">
      <button onClick={() => navigate(-1)} className="text-sm text-blue-700 hover:underline mb-6 block">
        ← Back
      </button>

      <div className="bg-white rounded-xl shadow p-8">
        {/* Title */}
        <div className="flex items-start justify-between gap-4 mb-6 flex-wrap">
          <div>
            <span className="text-xs bg-blue-100 text-blue-700 px-2 py-0.5 rounded-full">{scheme.scheme_type}</span>
            <h1 className="text-2xl font-bold text-gray-800 mt-2 leading-tight">{scheme.scheme_name}</h1>
            <p className="text-sm text-gray-400 mt-1">{scheme.scheme_id} · {scheme.ministry_or_department}</p>
          </div>
          {scheme.status && (
            <span className={`text-xs font-semibold px-3 py-1 rounded-full self-start ${statusColor}`}>
              {scheme.status}
            </span>
          )}
        </div>

        {/* Description */}
        {scheme.description && (
          <p className="text-gray-600 text-sm mb-6 leading-relaxed border-l-4 border-blue-200 pl-4">
            {scheme.description}
          </p>
        )}

        {/* Details */}
        <dl>
          <Row label="Benefits"            value={scheme.benefits} />
          <Row label="Eligibility"         value={scheme.eligibility_criteria} />
          <Row label="Target Beneficiaries"value={scheme.target_beneficiaries} />
          <Row label="Education Level"     value={scheme.education_level} />
          <Row label="Category"            value={scheme.category} />
          <Row label="Gender"              value={scheme.gender} />
          <Row label="Income Limit"        value={scheme.annual_income_limit ? `₹${scheme.annual_income_limit.toLocaleString("en-IN")}` : null} />
          <Row label="State"               value={scheme.state} />
          <Row label="Required Documents"  value={scheme.required_documents} />
          <Row label="Application Start"   value={scheme.application_start_date} />
          <Row label="Application End"     value={scheme.application_end_date} />
          <Row label="Last Updated"        value={scheme.last_updated_date} />
        </dl>

        {/* Actions */}
        <div className="flex gap-4 mt-8 flex-wrap">
          {scheme.application_url && (
            <a
              href={scheme.application_url}
              target="_blank"
              rel="noreferrer"
              className="bg-blue-700 text-white px-6 py-2.5 rounded-lg text-sm font-semibold hover:bg-blue-800 transition"
            >
              Apply Now →
            </a>
          )}
          {scheme.official_website && (
            <a
              href={scheme.official_website}
              target="_blank"
              rel="noreferrer"
              className="border border-blue-700 text-blue-700 px-6 py-2.5 rounded-lg text-sm font-semibold hover:bg-blue-50 transition"
            >
              Official Website
            </a>
          )}
        </div>
      </div>

      {/* Floating AI Chat Panel */}
      <ChatPanel scheme={scheme} />
    </div>
  );
}
