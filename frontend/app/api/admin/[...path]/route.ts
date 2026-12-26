import { proxy } from "@/lib/proxy";
import type { NextRequest } from "next/server";

async function forward(request: NextRequest, context: {params: Promise<{path: string[]}>}) {
  const path = (await context.params).path.join("/");
  const valid = request.method === "GET"
    ? /^(skills|audit|versions\/[0-9a-f-]{36})$/
    : /^(skills|versions\/[0-9a-f-]{36}\/(review|publish|archive|revoke))$/;
  if (!valid.test(path)) return new Response(null, {status:404});
  return proxy(request, "/admin/" + path);
}

export { forward as GET, forward as POST };
