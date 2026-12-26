import Link from "next/link";
import {notFound} from "next/navigation";
import {ContextStudio} from "@/components/context-studio";
import {get, type Skill} from "@/lib/catalog";

export default async function ContextPage({searchParams}:{searchParams:Promise<{skill?:string}>}) {
  const {skill}=await searchParams;
  if(skill!==undefined && (typeof skill!=="string" || !/^[a-z0-9]+(-[a-z0-9]+)*$/.test(skill))) notFound();
  const item=skill ? await get<Skill>("/skills/"+skill).catch(()=>undefined) : null;
  if(skill && item===null) notFound();
  if(item===undefined) return <main role="alert" className="p-10">Skill indisponível. <Link href="/context">Criar contexto sem skill</Link></main>;
  return <main className="mx-auto max-w-6xl space-y-6 px-5 py-10">
    <nav className="flex flex-wrap justify-between gap-4 text-teal-800 underline">
      <Link href="/skills">← Catálogo</Link>
      {item && <Link href={"/skills/"+item.manifest.slug}>Detalhes da skill</Link>}
    </nav>
    <header className="space-y-3">
      <h1 className="text-4xl font-bold tracking-tight">Context Studio</h1>
      <p className="max-w-2xl text-slate-600">Descreva a tarefa e inclua só o que ajuda a resolvê-la. Revise o texto antes de levar para sua ferramenta de IA.</p>
    </header>
    <ContextStudio key={skill??"standalone"} skill={item?.manifest}/>
  </main>;
}
