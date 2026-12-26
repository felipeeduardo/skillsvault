import { api } from "@/lib/catalog";

export async function GET(request: Request, context: {params: Promise<{slug:string}>}) {
  const { slug } = await context.params;
  const query = new URL(request.url).searchParams;
  const version = query.get("version") ?? "";
  const format = query.get("format") ?? "";
  if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(slug) || !/^\d+\.\d+\.\d+$/.test(version) ||
      !["zip","markdown","prompt"].includes(format)) return new Response(null,{status:400});
  const upstream = await fetch(`${api}/skills/${slug}/versions/${version}/export?format=${format}`,{cache:"no-store"});
  if (!upstream.ok) return new Response(upstream.status===409 ? "Confira a integridade do pacote ou use o ZIP para incluir arquivos auxiliares." : "Versão indisponível.", {status:upstream.status});
  const headers = new Headers({"Cache-Control":"no-store","X-Content-Type-Options":"nosniff"});
  for (const name of ["content-type","content-disposition"]) {
    const value = upstream.headers.get(name);
    if (value) headers.set(name,value);
  }
  return new Response(upstream.body,{headers});
}
