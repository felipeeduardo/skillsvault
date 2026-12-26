import Link from "next/link";
import { Card } from "@/components/ui/card";
import { get, type Category, type Skill } from "@/lib/catalog";

type Params = Record<string, string | string[] | undefined>;

export default async function Catalog({ searchParams }: { searchParams: Promise<Params> }) {
  const params = await searchParams;
  const value = (key: string) => typeof params[key] === "string" ? params[key] : "";
  const offset = Math.max(0, Math.min(1000000, Number.parseInt(value("offset")) || 0));
  const query = new URLSearchParams({ q: value("q").slice(0,100), category: value("category"), type: value("type") });
  const page = (n: number) => "/skills?" + query + "&offset=" + n;
  const [categories, skills] = await Promise.all([
    get<Category[]>("/categories"),
    get<Skill[]>("/skills?" + query + "&limit=13&offset=" + offset),
  ]).catch(() => [null, null] as const);
  return <main className="mx-auto max-w-6xl px-6 py-12">
    <nav className="flex flex-wrap gap-4">
    <Link href="/" className="font-bold text-teal-800">← SkillVault</Link>
    <Link href="/builder" className="text-teal-800 underline">Experimentar o Builder</Link>
    <Link href="/context" className="text-teal-800 underline">Context Studio</Link>
    <Link href="/library" className="ml-auto text-teal-800 underline">Minha biblioteca</Link>
    <Link href="/login" className="float-right text-teal-800 underline">Minha conta</Link>
    </nav>
    <h1 className="my-8 text-4xl font-bold tracking-tight">Catálogo de skills</h1>
    <form className="grid gap-3 md:grid-cols-[2fr_1fr_1fr_auto]">
      <input aria-label="Buscar por tarefa" name="q" maxLength={100} placeholder="Qual tarefa você quer realizar?" defaultValue={query.get("q") ?? ""}/>
      <select aria-label="Categoria" name="category" defaultValue={value("category")}>
        <option value="">Todas as categorias</option>
        {categories?.map(c => <option key={c.slug} value={c.slug}>{c.name}</option>)}
      </select>
      <select aria-label="Tipo" name="type" defaultValue={value("type")}>
        <option value="">Todos os tipos</option>
        <option value="instruction">Instrução</option><option value="context">Contexto</option>
        <option value="tool">Ferramenta</option><option value="workflow">Fluxo de trabalho</option>
      </select>
      <button className="action">Buscar</button>
    </form>
    <section aria-label="Resultados" className="my-8 grid gap-5 md:grid-cols-2 lg:grid-cols-3">
      {skills?.slice(0,12).map(({manifest:m,description,category}) =>
        <Link href={"/skills/"+m.slug} key={m.slug}>
          <Card className="h-full p-6 hover:border-teal-700">
            <p className="text-sm text-teal-800">{category} · v{m.version}</p>
            <h2 className="my-3 text-xl font-semibold">{m.title}</h2>
            <p>{description}</p>
          </Card>
        </Link>)}
    </section>
    {!skills ? <p role="alert">Catálogo indisponível. Tente novamente em instantes.</p> :
      !skills.length && <p>{categories?.length ? "Nenhum resultado. Tente outro termo ou remova os filtros." : "Ainda não há skills publicadas."}</p>}
    <nav className="mt-6 flex gap-6 text-teal-800 underline">
      <Link href="/skills">Limpar filtros</Link>
      {offset>0 && <Link href={page(offset-12)}>Anterior</Link>}
      {skills && skills.length>12 && <Link href={page(offset+12)}>Próxima</Link>}
    </nav>
  </main>;
}
