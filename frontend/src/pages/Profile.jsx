import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { postRecommend } from "../api";

const EDUCATION_OPTIONS = ["School", "Diploma", "UG", "PG", "PhD", "PostDoctoral"];
const CATEGORY_OPTIONS  = ["General", "SC", "ST", "OBC", "Minority", "PWD", "Women", "Farmers", "NER", "CAPF", "Youth", "Entrepreneurs"];
const GENDER_OPTIONS    = ["Male", "Female", "Other"];

const STATES = [
  "ALL","Andhra Pradesh","Arunachal Pradesh","Assam","Bihar","Chhattisgarh",
  "Goa","Gujarat","Haryana","Himachal Pradesh","Jharkhand","Karnataka","Kerala",
  "Madhya Pradesh","Maharashtra","Manipur","Meghalaya","Mizoram","Nagaland",
  "Odisha","Punjab","Rajasthan","Sikkim","Tamil Nadu","Telangana","Tripura",
  "Uttar Pradesh","Uttarakhand","West Bengal","Delhi","Jammu and Kashmir",
  "Ladakh","Puducherry",
];

const inputCls = "border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400";

// Defined OUTSIDE Profile so React doesn't recreate it on every render
function Field({ label, children }) {
  return (
    <div className="flex flex-col gap-1">
      <label className="text-sm font-medium text-gray-600">{label}</label>
      {children}
    </div>
  );
}

export default function Profile() {
  const navigate = useNavigate();
  const [form, setForm] = useState({
    age: "", gender: "Male", education: "UG",
    annual_income: "", state: "Tamil Nadu", category: "OBC", top_n: 10,
  });
  const [loading, setLoading] = useState(false);
  const [error, setError]     = useState("");

  const set    = (k) => (e) => setForm((p) => ({ ...p, [k]: e.target.value }));
  const setNum = (k) => (e) => {
    const val = e.target.value;
    if (val === "" || /^\d+$/.test(val)) setForm((p) => ({ ...p, [k]: val }));
  };

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const payload = { ...form, age: +form.age, annual_income: +form.annual_income, top_n: +form.top_n };
      const { data } = await postRecommend(payload);
      navigate("/recommendations", { state: { data, profile: form } });
    } catch (err) {
      setError(err.response?.data?.detail || "Server error. Is the backend running?");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto px-4 py-12">
      <h1 className="text-3xl font-bold text-blue-700 mb-2">Your Profile</h1>
      <p className="text-gray-500 mb-8 text-sm">Fill in your details to discover matching schemes.</p>

      <form onSubmit={submit} className="bg-white rounded-xl shadow p-8 grid grid-cols-1 sm:grid-cols-2 gap-6">
        <Field label="Age">
          <input type="text" inputMode="numeric" required value={form.age} onChange={setNum("age")} className={inputCls} placeholder="e.g. 20" />
        </Field>

        <Field label="Gender">
          <select value={form.gender} onChange={set("gender")} className={inputCls}>
            {GENDER_OPTIONS.map((g) => <option key={g}>{g}</option>)}
          </select>
        </Field>

        <Field label="Education Level">
          <select value={form.education} onChange={set("education")} className={inputCls}>
            {EDUCATION_OPTIONS.map((e) => <option key={e}>{e}</option>)}
          </select>
        </Field>

        <Field label="Annual Family Income (₹)">
          <input type="text" inputMode="numeric" required value={form.annual_income} onChange={setNum("annual_income")} className={inputCls} placeholder="e.g. 250000" />
        </Field>

        <Field label="State">
          <select value={form.state} onChange={set("state")} className={inputCls}>
            {STATES.map((s) => <option key={s}>{s}</option>)}
          </select>
        </Field>

        <Field label="Category">
          <select value={form.category} onChange={set("category")} className={inputCls}>
            {CATEGORY_OPTIONS.map((c) => <option key={c}>{c}</option>)}
          </select>
        </Field>

        <Field label="Results to show">
          <input type="text" inputMode="numeric" value={form.top_n} onChange={setNum("top_n")} className={inputCls} />
        </Field>

        <div className="sm:col-span-2">
          {error && <p className="text-red-500 text-sm mb-3">{error}</p>}
          <button
            type="submit"
            disabled={loading}
            className="w-full bg-blue-700 text-white py-3 rounded-lg font-semibold hover:bg-blue-800 transition disabled:opacity-50"
          >
            {loading ? "Finding schemes…" : "Find Matching Schemes →"}
          </button>
        </div>
      </form>
    </div>
  );
}
