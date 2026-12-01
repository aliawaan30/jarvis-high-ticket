import { base44 as appClient } from "@/api/base44Client";
import { invoke } from "@/agency-hq/api/hqFunctions";
const functions = { invoke };
export const base44 = new Proxy(appClient, {
  get(target, prop, receiver) {
    if (prop === "functions") return functions;
    return Reflect.get(target, prop, receiver);
  }
});
