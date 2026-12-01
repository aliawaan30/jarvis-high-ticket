import { useEffect } from "react";
import { BrowserRouter as Router, Route, Routes, Link } from "react-router-dom";
import { Toaster } from "@/components/ui/toaster";
import "./agency-hq.css";
import HudUrlSync from "./HudUrlSync";
import ScrollToTop from "./components/ScrollToTop";
import UserNotRegisteredError from "@/agency-hq/components/UserNotRegisteredError";
import { useAuth } from "@/agency-hq/lib/AuthContext";
import Hud from "@/agency-hq/pages/hq/Hud";
import Pipeline from "@/agency-hq/pages/hq/Pipeline";
import Leads from "@/agency-hq/pages/hq/Leads";
import LeadDetail from "@/agency-hq/pages/hq/LeadDetail";
import Campaigns, { CampaignDetail } from "@/agency-hq/pages/hq/Campaigns";
import Clients from "@/agency-hq/pages/hq/Clients";
import Results from "@/agency-hq/pages/hq/Results";
import Settings from "@/agency-hq/pages/Settings";
if (typeof document !== "undefined" && !document.getElementById("agency-hq-fonts")) {
  [
    "https://fonts.googleapis.com/css2?family=Geist:wght@100..900&family=Geist+Mono:wght@100..900&display=swap",
    "https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap"
  ].forEach((href, i) => {
    const link = document.createElement("link");
    link.id = i ? "agency-hq-fonts-" + i : "agency-hq-fonts";
    link.rel = "stylesheet";
    link.href = href;
    document.head.appendChild(link);
  });
}
const Spinner = () => <div className="fixed inset-0 flex items-center justify-center" style={{ background: "#051838" }}>
    <div className="w-8 h-8 border-4 border-slate-700 border-t-sky-300 rounded-full animate-spin" />
  </div>;
function SignIn() {
  const { navigateToLogin } = useAuth();
  useEffect(() => {
    navigateToLogin();
  }, []);
  return <Spinner />;
}
function NotFound() {
  return <div className="min-h-screen flex flex-col items-center justify-center gap-3" style={{ background: "#051838", color: "#EAF4FF" }}>
      <p>Page not found.</p>
      <Link to="/" style={{ color: "#52B5FF" }}>Back to your HUD</Link>
    </div>;
}
function AuthenticatedApp() {
  const { isLoadingAuth, isAuthenticated, authError } = useAuth();
  if (isLoadingAuth) return <Spinner />;
  if (authError?.type === "user_not_registered") return <UserNotRegisteredError />;
  if (!isAuthenticated) return <SignIn />;
  return <Routes>
      <Route path="/" element={<Hud />} />
      <Route path="/pipeline" element={<Pipeline />} />
      <Route path="/leads" element={<Leads />} />
      <Route path="/leads/:id" element={<LeadDetail />} />
      <Route path="/campaigns" element={<Campaigns />} />
      <Route path="/campaigns/:id" element={<CampaignDetail />} />
      <Route path="/clients" element={<Clients />} />
      <Route path="/results" element={<Results />} />
      <Route path="/settings" element={<Settings />} />
      <Route path="*" element={<NotFound />} />
    </Routes>;
}
export default function App() {
  return <Router>
      <ScrollToTop />
      <HudUrlSync />
      <AuthenticatedApp />
      <Toaster />
    </Router>;
}
