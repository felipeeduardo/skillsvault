import Link from "next/link";
import {notFound} from "next/navigation";
import {Builder} from "@/components/builder";
import {get, type Skill} from "@/lib/catalog";

export default async function Customize({params}:{params:Promise<{slug:string}>}){
  const {slug}=await params;
  if(!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(slug)) notFound();
  const skill=await get<Skill>("/skills/"+slug).catch(()=>undefined);
  if(skill===null) notFound();
  if(!skill) return <main className="p-10" role="alert">Serviço indisponível. <Link href="/skills">Voltar ao catálogo</Link></main>;
  const m=skill.manifest;
  return <main className="mx-auto max-w-6xl space-y-6 px-6 py-12">
    <Link className="text-teal-800 underline" href={"/skills/"+slug}>← Detalhes da skill</Link>
    <h1 className="text-4xl font-bold">{m.title}</h1>
    <p>Versão {m.version} · A prévia é temporária e não altera a skill publicada.</p>
    {!m.parameters.length && <Link className="block text-teal-800 underline" href="/builder">Experimentar o formulário de exemplo</Link>}
    <Link className="block text-teal-800 underline" href={"/editor/"+slug}>Modo avançado · Editar Markdown original</Link>
    <Builder source={m} key={slug+m.version} fields={m.parameters} path={slug+"/"+m.version}/>
  </main>;
}
