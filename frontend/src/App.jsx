import { Component } from "react";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import Navbar          from "./components/Navbar";
import Home            from "./pages/Home";
import Profile         from "./pages/Profile";
import Recommendations from "./pages/Recommendations";
import SchemeDetail    from "./pages/SchemeDetail";
import Reminders       from "./pages/Reminders";
import AIAdvisor       from "./pages/AIAdvisor";

class ErrorBoundary extends Component {
  state = { error: null };
  static getDerivedStateFromError(error) { return { error }; }
  render() {
    if (this.state.error) return (
      <div className="max-w-xl mx-auto px-4 py-20 text-center">
        <p className="text-red-500 font-semibold text-lg mb-2">Something went wrong on this page.</p>
        <p className="text-gray-400 text-sm mb-6">{this.state.error.message}</p>
        <button
          onClick={() => { this.setState({ error: null }); window.history.back(); }}
          className="bg-blue-700 text-white px-5 py-2 rounded-lg text-sm"
        >Go Back</button>
      </div>
    );
    return this.props.children;
  }
}

export default function App() {
  return (
    <BrowserRouter>
      <Navbar />
      <main className="min-h-screen">
        <ErrorBoundary>
          <Routes>
            <Route path="/"                element={<Home />} />
            <Route path="/profile"         element={<Profile />} />
            <Route path="/recommendations" element={<Recommendations />} />
            <Route path="/scheme/:id"      element={<SchemeDetail />} />
            <Route path="/reminders"       element={<Reminders />} />
            <Route path="/advisor"         element={<AIAdvisor />} />
          </Routes>
        </ErrorBoundary>
      </main>
    </BrowserRouter>
  );
}
