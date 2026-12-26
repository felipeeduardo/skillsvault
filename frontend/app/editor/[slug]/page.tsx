import Link from "next/link";
import { notFound } from "next/navigation";
import { MarkdownEditor } from "@/components/markdown-editor";
import { get, type Skill } from "@/lib/catalog";

export default async function EditorPage({ params }: { params: Promise<{slug:string}> }) {
  const { slug } = await params;
  if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(slug)) notFound();
  const skill = await get<Skill>("/skills/"+slug).catch(()=>undefined);
  if (skill === null) notFound();
  if (!skill) return <main className="p-10" role="alert">Serviço indisponível. <Link href="/skills">Voltar ao catálogo</Link></main>;
  return <main className="mx-auto max-w-7xl space-y-5 px-5 py-9">
    <nav className="flex flex-wrap justify-between gap-4 text-teal-800 underline">
      <Link href={"/skills/"+slug}>← Detalhes da skill</Link>
      <Link href={"/builder/"+slug}>Formulário guiado</Link>
    </nav>
    <div>
      <p className="text-sm font-medium text-teal-800">{skill.manifest.title} · v{skill.manifest.version}</p>
      <h1 className="mt-2 text-3xl font-bold tracking-tight">Editor Markdown</h1>
    </div>
    <p>Edite uma cópia temporária do original. A validação envia o texto à API local. Salve na biblioteca ou copie o texto antes de sair.</p>
    <MarkdownEditor origin={skill.manifest} key={skill.manifest.version+slug} original={skill.markdown}/>
  </main>;
}
