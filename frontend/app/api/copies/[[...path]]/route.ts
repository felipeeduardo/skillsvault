import type { NextRequest } from "next/server";
import { proxy } from "@/lib/proxy";

async function forward(request: NextRequest, context: {params: Promise<{path?:string[]}>}) {
  const parts=(await context.params).path ?? [];
  const [id,action]=parts;
  const method=request.method;
  const allowed=parts.length===0 ? ["GET","POST"] :
    parts.length===1 ? ["GET","PATCH","DELETE"] :
    parts.length===2 && action==="export" ? ["GET"] : [];
  if(!allowed.includes(method) || (id && !/^[a-f0-9-]{36}$/.test(id))) return new Response(null,{status:404});
  const query=new URLSearchParams();
  for(const key of ["limit","offset","revision"]){
    const value=request.nextUrl.searchParams.get(key);
    if(value!==null) query.set(key,value);
  }
  const suffix=parts.length ? "/"+parts.join("/") : "";
  return proxy(request,"/me/skills"+suffix+(query.size?"?"+query:""));
}

export {forward as GET,forward as POST,forward as PATCH,forward as DELETE};
