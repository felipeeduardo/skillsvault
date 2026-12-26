import { FavoriteButton } from "@/components/favorite-button";
import Link from "next/link";
import { notFound } from "next/navigation";
import { get, type Skill } from "@/lib/catalog";

export default async function Details({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(slug)) notFound();
  const skill = await get<Skill>("/skills/" + slug).catch(() => undefined);
  if (skill === null) notFound();
  if (!skill) return <main role="alert" className="p-10">Serviço indisponível. <Link href="/skills">Voltar ao catálogo</Link></main>;
  const m = skill.manifest;
  const download = (format: string) => "/skills/"+slug+"/export?version="+encodeURIComponent(m.version)+"&format="+format;
  return <main className="mx-auto max-w-3xl space-y-6 px-6 py-12">
    <Link href="/skills" className="text-teal-800">← Catálogo</Link>
    <p className="mt-8">{skill.category} · v{m.version} · {m.author} · {m.license}</p>
    <h1 className="text-4xl font-bold">{m.title}</h1>
    <p className="text-xl">{skill.description}</p>
    <FavoriteButton key={skill.skill_id} id={skill.skill_id} />
    <Link className="block text-teal-800 underline" href={"/context?skill="+slug}>Usar no Context Studio</Link>
    <Link className="block text-teal-800 underline" href={"/editor/"+slug}>Editar Markdown em modo avançado</Link>
    <Link className="block text-teal-800 underline" href={"/builder/"+slug}>{m.parameters.length ? "Personalizar skill" : "Conferir prompt no Builder"}</Link>
    <h2 className="text-xl font-semibold">Exemplos</h2>
    {m.usage_examples.map((example,i)=><p key={i}>{example}</p>)}
    <h2 className="text-xl font-semibold">Antes de usar</h2>
    <p>Limitações: {m.limitations.join(" · ")}</p>
    <p>Permissões: {m.permissions.join(", ") || "Nenhuma declarada"}</p>
    <p>Dependências: {m.dependencies.map(d=>Object.values(d).join(" · ")).join(", ") || "Nenhuma declarada"}</p>
    <p>Compatibilidade: {m.compatibility.map(c=>Object.values(c).join(" · ")).join(", ") || "Não testada"}</p>
    <details><summary className="cursor-pointer">Conferir instruções</summary>
      <pre className="mt-4 whitespace-pre-wrap break-words">{skill.markdown}</pre>
    </details>
    <h2 className="text-xl font-semibold">Como usar</h2>
    <p>Abra o prompt, revise os dados e copie o texto para sua conversa. Se a ferramenta aceitar pacotes de skills, baixe o ZIP e siga as instruções de importação dela.</p>
    <div className="flex flex-wrap gap-3">
      <a className="action" href={download("prompt")}>Abrir prompt</a>
      <a className="action" href={download("zip")}>Baixar ZIP</a>
      <a className="action" href={download("markdown")}>Baixar SKILL.md</a>
    </div>
    <p>Se houver arquivos auxiliares, use o ZIP para manter o pacote completo.</p>
  </main>;
}
