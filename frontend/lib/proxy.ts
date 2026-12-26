import { api } from "@/lib/catalog";
import { NextRequest } from "next/server";

export async function proxy(request: NextRequest, path: string) {
  const read = request.method === "GET";
  const headers = new Headers();
  for (const key of ["origin","x-skillvault","content-type"]) {
    const value = request.headers.get(key);
    if (value) headers.set(key,value);
  }
  const token = request.cookies.get("sv_session")?.value;
  if (token && /^[a-zA-Z0-9_-]{43}$/.test(token)) headers.set("cookie","sv_session="+token);
  const response = await fetch(api + path, {
    method: request.method, headers, body: read ? undefined : await request.text(),
    cache: "no-store", redirect: "error", signal: AbortSignal.timeout(10000),
  });
  const outgoing = new Headers({"Cache-Control":"no-store","Content-Type":"application/json"});
  if (response.ok && path.endsWith("/export")) {
    outgoing.set("Content-Type","text/plain; charset=utf-8");
    outgoing.set("X-Content-Type-Options","nosniff");
    outgoing.set("Content-Disposition",response.headers.get("content-disposition") ?? "attachment");
  }
  const cookie = response.headers.get("set-cookie");
  if (cookie) outgoing.set("set-cookie",cookie);
  return new Response(response.body,{status:response.status,headers:outgoing});
}

