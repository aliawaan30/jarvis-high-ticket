import { createFileRoute } from "@tanstack/react-router";
async function handle({ request, params }) {
  const { getHandler } = await import("@/agency-hq/server/registry.server");
  const fn = getHandler(params.name);
  if (!fn) return Response.json({ error: "not_found", name: params.name }, { status: 404 });
  return fn(request);
}
export const Route = createFileRoute("/api/hq/$name")({
  server: {
    handlers: { GET: handle, POST: handle, OPTIONS: handle }
  }
});
