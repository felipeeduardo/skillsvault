import { Card } from "@/components/ui/card";

export default function Home() {
  return (
    <main className="grid min-h-dvh place-items-center bg-slate-50 p-6 text-slate-950">
      <Card className="w-full max-w-md p-9">
        <p className="flex items-center gap-2 text-sm font-medium text-emerald-800">
          <span className="size-2 rounded-full bg-emerald-600" />
          Interface carregada
        </p>
        <h1 className="mt-6 text-4xl font-bold tracking-tight">SkillVault</h1>
        <p className="mt-2 text-slate-600">Ambiente de desenvolvimento · Fase 0</p>
      </Card>
    </main>
  );
}
