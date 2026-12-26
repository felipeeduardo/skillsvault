import type { NextRequest } from "next/server";
import { proxy } from "@/lib/proxy";

export function GET(request: NextRequest) {
  const params = new URLSearchParams();
  for (const key of ["skill_id", "limit", "offset"]) {
    const value = request.nextUrl.searchParams.get(key);
    if (value !== null) params.set(key, value);
  }
  return proxy(request, "/me/favorites?" + params);
}

export function POST(request: NextRequest) {
  return proxy(request, "/me/favorites");
}
