import { proxy } from "@/lib/proxy";
import { NextRequest } from "next/server";

async function forward(request: NextRequest, context: {params: Promise<{action: string}>}) {
  const { action } = await context.params;
  const read = request.method === "GET";
  if (read ? action !== "me" : !["register","login","logout","recovery","reset"].includes(action)) {
    return new Response(null,{status:404});
  }
  return proxy(request, read ? "/users/me" : "/auth/"+action);
}

export { forward as GET, forward as POST };
