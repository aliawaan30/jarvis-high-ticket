import { useEffect } from "react";
import { useAuth } from "@/agency-hq/lib/AuthContext";
import { invoke } from "@/agency-hq/api/hqFunctions";
let done = false;
export default function HudUrlSync() {
  const { isAuthenticated, user } = useAuth();
  useEffect(() => {
    if (done || !isAuthenticated || user?.role !== "admin") return;
    if (window.self !== window.top || window.location.protocol !== "https:") return;
    done = true;
    invoke("upsertProfile", { hud_url: window.location.origin }).catch(() => {
      done = false;
    });
  }, [isAuthenticated, user]);
  return null;
}
