import { useLocation, useNavigate, Link } from "react-router-dom";
import ScoreBar from "../components/ScoreBar";

export default function Recommendations() {
  const { state } = useLocation();
  const navigate  = useNavigate();

  if (!state?.data) {
    return (
      <div className="max-w-2xl mx-auto px-4 py-20 text-center">
        <p className="text-gray-500 mb-4">No results yet. Please fill your profile first.</p>
        <button onClick={() => navigate("/profile")} className="bg-blue-700 text-white px-6 py-2 rounded-lg">
          Go to Profile
        </button>
      </div>
    );
  }

  const { recommendations, total_found, user_profile } = state.data;

  const statusBadge = (date) => {
    if (!date || date === "nan") return null;
    const diff = Math.ceil((new Date(date) - new Date()) / 86400000);
    if (diff < 0)  return <span className="text-xs bg-red-100 text-red-600 px-2 py-0.5 rounded-full">Closed</span>;
    if (diff <= 7) return <span className="text-xs bg-orange-100 text-orange-600 px-2 py-0.5 rounded-full">Closing in {diff}d</span>;
    return           <span className="text-xs bg-green-100 text-green-600 px-2 py-0.5 rounded-full">Open</span>;
  };

  return (
    <div className="max-w-5xl mx-auto px-4 py-10">
      {/* Header */}
      <div className="flex items-center justify-between mb-2 flex-wrap gap-3">
        <div>
          <h1 className="text-2xl font-bold text-blue-700">Recommended Schemes</h1>
          <p className="text-gray-500 text-sm mt-1">
            Found <span className="font-semibold text-gray-700">{total_found}</span> matches for{" "}
            <span className="font-semibold text-gray-700">
              {user_profile.education} · {user_profile.category} · {user_profile.state}
            </span>
          </p>
        </div>
        <button
          onClick={() => navigate("/profile")}
          className="text-sm border border-blue-700 text-blue-700 px-4 py-2 rounded-lg hover:bg-blue-50 transition"
        >
          ← Change Profile
        </button>
      </div>

      {/* Cards */}
      <div className="mt-6 grid gap-5">
        {recommendations.map((s, i) => (
          <div key={s.scheme_id} className="bg-white rounded-xl shadow hover:shadow-md transition p-5">
            <div className="flex items-start justify-between gap-4 flex-wrap">
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-1 flex-wrap">
                  <span className="text-xs bg-blue-100 text-blue-700 px-2 py-0.5 rounded-full font-medium">
                    #{i + 1}
                  </span>
                  <span className="text-xs bg-gray-100 text-gray-500 px-2 py-0.5 rounded-full">
                    {s.scheme_type}
                  </span>
                  {statusBadge(s.application_end_date)}
                </div>
                <h2 className="font-semibold text-gray-800 text-base leading-snug">{s.scheme_name}</h2>
                <p className="text-sm text-gray-500 mt-1">📍 {s.state}</p>
              </div>
            </div>

            {/* Score */}
            <div className="mt-4">
              <ScoreBar score={s.match_score} />
            </div>

            {/* Reasons */}
            <div className="mt-3 flex flex-wrap gap-2">
              {s.match_reasons.map((r) => (
                <span key={r} className="text-xs bg-green-50 text-green-700 border border-green-200 px-2 py-0.5 rounded-full">
                  {r}
                </span>
              ))}
            </div>

            {/* Benefits + Footer */}
            {s.benefits && (
              <p className="mt-3 text-sm text-gray-600">
                <span className="font-medium">Benefits:</span> {s.benefits}
              </p>
            )}

            <div className="mt-4 flex items-center justify-between flex-wrap gap-3">
              {s.application_end_date && s.application_end_date !== "nan" && (
                <p className="text-xs text-gray-400">Last date: {s.application_end_date}</p>
              )}
              <div className="flex gap-3 ml-auto">
                <Link
                  to={`/scheme/${s.scheme_id}`}
                  className="text-sm text-blue-700 font-medium hover:underline"
                >
                  View Details
                </Link>
                {s.application_url && (
                  <a
                    href={s.application_url}
                    target="_blank"
                    rel="noreferrer"
                    className="text-sm bg-blue-700 text-white px-4 py-1.5 rounded-lg hover:bg-blue-800 transition"
                  >
                    Apply Now →
                  </a>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
