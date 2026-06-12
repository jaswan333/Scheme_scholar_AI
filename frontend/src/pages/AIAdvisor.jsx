import { useState, useRef, useEffect } from "react";
import { postRAGChat, extractProfile, postRecommend } from "../api";
import { useNavigate } from "react-router-dom";

const SUGGESTED = [
  "Which scholarships are available for OBC students?",
  "Which schemes are currently open for applications?",
  "What documents are usually required for scholarships?",
  "Which schemes support higher education in Tamil Nadu?",
  "I am a first-generation SC student from Bihar. What schemes can I apply for?",
  "Which scholarships cover tuition fees for engineering students?",
];

function UserBubble({ content }) {
  return (
    <div className="flex justify-end mb-4">
      <div className="max-w-[75%] bg-blue-600 text-white px-4 py-3 rounded-2xl rounded-br-sm text-sm leading-relaxed whitespace-pre-wrap">
        {content}
      </div>
    </div>
  );
}

function BotBubble({ content, sources, loading }) {
  if (loading) return (
    <div className="flex justify-start mb-4">
      <div className="w-8 h-8 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center text-white text-xs mr-3 mt-1 shrink-0">AI</div>
      <div className="bg-gray-100 px-4 py-3 rounded-2xl rounded-bl-sm">
        <span className="flex gap-1 items-center">
          <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: "0ms" }} />
          <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: "150ms" }} />
          <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: "300ms" }} />
        </span>
      </div>
    </div>
  );

  return (
    <div className="flex justify-start mb-4">
      <div className="w-8 h-8 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center text-white text-xs mr-3 mt-1 shrink-0">AI</div>
      <div className="max-w-[80%]">
        <div className="bg-gray-100 text-gray-800 px-4 py-3 rounded-2xl rounded-bl-sm text-sm leading-relaxed whitespace-pre-wrap">
          {content}
        </div>
        {sources && sources.length > 0 && (
          <div className="mt-2 flex flex-wrap gap-1.5">
            {sources.map((s) => (
              <a
                key={s.scheme_id}
                href={`/scheme/${s.scheme_id}`}
                className="text-xs bg-white border border-blue-200 text-blue-700 px-2 py-1 rounded-full hover:bg-blue-50 transition"
              >
                📋 {s.scheme_name?.length > 30 ? s.scheme_name.slice(0, 30) + "…" : s.scheme_name}
              </a>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default function AIAdvisor() {
  const [messages,  setMessages]  = useState([]);
  const [input,     setInput]     = useState("");
  const [loading,   setLoading]   = useState(false);
  const [detecting, setDetecting] = useState(false);
  const bottomRef                 = useRef(null);
  const inputRef                  = useRef(null);
  const navigate                  = useNavigate();

  useEffect(() => {
    setMessages([{
      role: "assistant",
      content: "Hi! I'm your AI Scheme Advisor 🎓\n\nI can help you find scholarships and government schemes using semantic search across our entire database.\n\nTry asking something like:\n• \"Which scholarships are available for OBC students?\"\n• \"I am a 20-year-old engineering student from Tamil Nadu, what schemes suit me?\"\n• \"Which schemes are currently open?\"",
      sources: [],
    }]);
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const send = async (text) => {
    const question = (text || input).trim();
    if (!question || loading) return;
    setInput("");

    const updated = [...messages, { role: "user", content: question }];
    setMessages(updated);
    setLoading(true);

    // Build history for multi-turn (skip greeting, last 6 messages)
    const history = updated.slice(1).slice(-6).map((m) => ({
      role: m.role, content: m.content,
    }));

    try {
      const { data } = await postRAGChat(question, history);
      setMessages((prev) => [...prev, {
        role: "assistant",
        content: data.answer,
        sources: data.sources || [],
      }]);
    } catch {
      setMessages((prev) => [...prev, {
        role: "assistant",
        content: "Sorry, I couldn't reach the AI service. Please make sure the backend is running.",
        sources: [],
      }]);
    } finally {
      setLoading(false);
    }
  };

  // Detect profile from text and navigate to recommendations
  const handleProfileDetect = async () => {
    const text = input.trim();
    if (!text) return;
    setDetecting(true);
    try {
      const { data: profile } = await extractProfile(text);
      const { data: recs }    = await postRecommend({ ...profile, top_n: 10 });
      navigate("/recommendations", { state: { data: recs, profile } });
    } catch {
      alert("Could not extract profile. Try using the Profile page instead.");
    } finally {
      setDetecting(false);
    }
  };

  return (
    <div className="flex h-[calc(100vh-64px)]">

      {/* Left sidebar — history summary */}
      <aside className="hidden lg:flex flex-col w-64 bg-gray-50 border-r border-gray-200 p-4 shrink-0">
        <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-3">Conversation</p>
        <div className="flex-1 overflow-y-auto space-y-1">
          {messages.filter((m) => m.role === "user").map((m, i) => (
            <div key={i} className="text-xs text-gray-600 bg-white border border-gray-100 rounded-lg px-3 py-2 truncate">
              {m.content}
            </div>
          ))}
          {messages.filter((m) => m.role === "user").length === 0 && (
            <p className="text-xs text-gray-400 italic">Your questions will appear here.</p>
          )}
        </div>
        <button
          onClick={() => setMessages([{
            role: "assistant",
            content: "Hi! I'm your AI Scheme Advisor 🎓\n\nAsk me anything about scholarships and government schemes!",
            sources: [],
          }])}
          className="mt-4 text-xs text-red-500 hover:text-red-700 text-left"
        >
          🗑 Clear conversation
        </button>
      </aside>

      {/* Main chat area */}
      <div className="flex-1 flex flex-col min-w-0">

        {/* Header */}
        <div className="bg-white border-b border-gray-200 px-6 py-3 flex items-center gap-3">
          <div className="w-9 h-9 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center text-white text-sm">🤖</div>
          <div>
            <p className="font-semibold text-gray-800 text-sm">AI Scheme Advisor</p>
            <p className="text-xs text-gray-400">Powered by Groq · Llama-3.1-8B · RAG Search</p>
          </div>
        </div>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto px-6 py-6">
          {messages.map((m, i) =>
            m.role === "user"
              ? <UserBubble key={i} content={m.content} />
              : <BotBubble  key={i} content={m.content} sources={m.sources} />
          )}
          {loading && <BotBubble loading />}
          <div ref={bottomRef} />
        </div>

        {/* Suggested prompts — show only at start */}
        {messages.length <= 1 && (
          <div className="px-6 pb-3 grid grid-cols-1 sm:grid-cols-2 gap-2">
            {SUGGESTED.map((s) => (
              <button
                key={s}
                onClick={() => send(s)}
                className="text-left text-xs bg-white border border-gray-200 text-gray-600 px-4 py-2.5 rounded-xl hover:border-blue-400 hover:text-blue-700 hover:bg-blue-50 transition"
              >
                💬 {s}
              </button>
            ))}
          </div>
        )}

        {/* Input bar */}
        <div className="border-t border-gray-200 bg-white px-6 py-4">
          <div className="flex gap-2 max-w-4xl mx-auto">
            <input
              ref={inputRef}
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && !e.shiftKey && send()}
              placeholder="Ask about scholarships, schemes, eligibility… or describe yourself!"
              className="flex-1 text-sm border border-gray-300 rounded-xl px-4 py-3 focus:outline-none focus:ring-2 focus:ring-blue-400"
              disabled={loading}
            />
            <button
              onClick={handleProfileDetect}
              disabled={detecting || !input.trim()}
              title="Detect my profile and find matching schemes"
              className="bg-purple-600 text-white px-4 rounded-xl hover:bg-purple-700 transition disabled:opacity-40 text-sm font-medium whitespace-nowrap"
            >
              {detecting ? "…" : "🎯 Match Me"}
            </button>
            <button
              onClick={() => send()}
              disabled={loading || !input.trim()}
              className="bg-blue-600 text-white px-5 rounded-xl hover:bg-blue-700 transition disabled:opacity-40 text-sm font-semibold"
            >
              Send
            </button>
          </div>
          <p className="text-center text-xs text-gray-400 mt-2">
            Use <span className="font-medium">Send</span> to ask a question · <span className="font-medium">🎯 Match Me</span> to extract your profile and find eligible schemes
          </p>
        </div>
      </div>
    </div>
  );
}
