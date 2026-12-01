import { createFileRoute } from "@tanstack/react-router";
import AgencyHQMount from "@/agency-hq/Mount";
export const Route = createFileRoute("/$")({
  head: () => ({ meta: [{ title: "Agency HQ" }] }),
  component: AgencyHQMount
});
