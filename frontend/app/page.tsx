import Link from "next/link";

export default function Home() {
  return (
    <main className="mx-auto max-w-5xl px-6 py-20 sm:py-36">
      <p className="text-sm font-semibold tracking-widest text-teal-800">BIBLIOTECA DE IA</p>
      <h1 className="mt-6 text-6xl font-bold tracking-tighter sm:text-8xl">SkillVault</h1>
      <p className="mt-6 max-w-xl text-xl leading-relaxed text-slate-600">
        Encontre instruções reutilizáveis para sua tarefa. Confira os exemplos e leve a skill para a ferramenta de IA que você usa.
      </p>
      <Link href="/skills" className="action mt-9">Explorar catálogo →</Link>
      <Link href="/context" className="ml-5 text-teal-800 underline">Context Studio</Link>
      <Link href="/login" className="ml-5 text-teal-800 underline">Minha conta</Link>
    </main>
  );
}
