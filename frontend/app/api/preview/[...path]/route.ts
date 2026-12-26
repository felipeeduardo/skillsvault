import type { NextRequest } from "next/server";
import { api } from "@/lib/catalog";

export async function POST(request: NextRequest, context: {params: Promise<{path:string[]}>}) {
  const parts = (await context.params).path;
  let path: string;
  if (parts.length === 1 && parts[0] === "example") path = "/builder/example/preview";
  else if (parts.length === 1 && parts[0] === "context") path = "/context/preview";
  else if (parts.length === 1 && parts[0] === "editor") path = "/editor/preview";
  else if (parts.length === 2 && /^[a-z0-9]+(-[a-z0-9]+)*$/.test(parts[0]) && /^\d+\.\d+\.\d+$/.test(parts[1])) {
    path = "/skills/"+parts[0]+"/versions/"+parts[1]+"/preview";
  } else return new Response(null,{status:404});
  const result = await fetch(api+path,{
    method:"POST", headers:{"Content-Type":"application/json"},
    body:await request.text(), cache:"no-store", signal:AbortSignal.timeout(10000),
  });
  return new Response(result.body,{status:result.status,headers:{"Content-Type":"application/json","Cache-Control":"no-store"}});
}
