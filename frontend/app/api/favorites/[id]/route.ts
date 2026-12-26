import type { NextRequest } from "next/server";
import { proxy } from "@/lib/proxy";

export async function DELETE(request: NextRequest, context: {params: Promise<{id: string}>}) {
  const { id } = await context.params;
  if (!/^[a-f0-9-]{36}$/.test(id)) return new Response(null, {status: 400});
  return proxy(request, "/me/favorites/" + id);
}
