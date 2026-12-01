import { lazy, Suspense, useEffect, useState } from "react";
const AgencyHQApp = lazy(() => import("./AgencyHQApp.jsx"));
function Splash() {
  return <div style={{ position: "fixed", inset: 0, background: "#051838" }} />;
}
export default function AgencyHQMount() {
  const [ready, setReady] = useState(false);
  useEffect(() => {
    setReady(true);
  }, []);
  if (!ready) return <Splash />;
  return <Suspense fallback={<Splash />}>
      <AgencyHQApp />
    </Suspense>;
}
