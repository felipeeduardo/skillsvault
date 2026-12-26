import Link from "next/link";
import {Builder} from "@/components/builder";
import {get, type Parameter} from "@/lib/catalog";

export default async function Example(){
  const fields=await get<Parameter[]>("/builder/example").catch(()=>null);
  return <main className="mx-auto max-w-6xl space-y-6 px-6 py-12">
    <Link href="/skills" className="text-teal-800 underline">← Catálogo</Link>
    <p className="text-sm font-semibold tracking-widest text-teal-800">SKILL BUILDER · EXEMPLO</p>
    <h1 className="text-4xl font-bold tracking-tight">Resumo de reunião</h1>
    <p>Experimente personalizar um prompt. Este exemplo fica fora do catálogo e não salva suas respostas.</p>
    {fields ? <Builder fields={fields} path="example"/> : <p role="alert">Exemplo indisponível. Tente novamente.</p>}
  </main>;
}
