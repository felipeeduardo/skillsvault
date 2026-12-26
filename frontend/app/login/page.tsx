"use client";

import Link from "next/link";
import { useEffect, useState, type FormEvent } from "react";
import { Card } from "@/components/ui/card";

const titles = {
  login: "Entrar",
  register: "Criar conta",
  recovery: "Solicitar recuperação",
  reset: "Redefinir senha",
  logout: "Sair",
};
type Action = keyof typeof titles;

export default function Account() {
  const [action, setAction] = useState<Action>("login");
  const [email, setEmail] = useState("");
  const [role, setRole] = useState("");
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(true);

  useEffect(() => {
    fetch("/api/account/me", { cache: "no-store" }).then(async response => {
      if (response.ok) {
        const profile = await response.json(); setEmail(profile.email); setRole(profile.role);
        setAction("logout");
      } else if (response.status !== 401) throw new Error();
    }).catch(() => setMessage("Não foi possível verificar sua sessão."))
      .finally(() => setBusy(false));
  }, []);

  function change(next: Action, notice = "") {
    setAction(next);
    setMessage(notice);
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const body = Object.fromEntries(new FormData(event.currentTarget));
    setBusy(true);
    setMessage("");
    try {
      const response = await fetch("/api/account/"+action, {
        method: "POST", headers: {"Content-Type":"application/json","X-SkillVault":"1"},
        body: JSON.stringify(body),
      });
      if (!response.ok) {
        const error = await response.json();
        setMessage(typeof error.detail === "string" ? error.detail : "Confira os dados e tente novamente.");
      } else if (action === "login") {
        const profile = await response.json(); setEmail(profile.email); setRole(profile.role);
        change("logout");
      } else if (action === "logout") {
        setEmail("");
        change("login", "Você saiu da conta.");
      } else if (action === "register") {
        change("login", "Solicitação recebida. Entre com seu e-mail e senha.");
      } else if (action === "recovery") {
        change("reset", "Se houver uma conta, solicite o código ao responsável pelo ambiente local. O prazo é de 15 minutos após a solicitação.");
      } else change("login","Senha atualizada. Entre novamente.");
    } catch {
      setMessage("Serviço indisponível. Tente novamente.");
    } finally {
      setBusy(false);
    }
  }

  return <main className="mx-auto max-w-lg px-5 py-16">
    <Link href="/skills" className="text-teal-800">← Voltar ao catálogo</Link>
    <Card className="mt-6 space-y-5 p-7">
      <h1 className="text-3xl font-bold">{action === "logout" ? "Minha conta" : titles[action]}</h1>
      {action === "logout" && <p className="break-all">{email}</p>}
      {action === "logout" && <Link className="block text-teal-800 underline" href="/library">Minha biblioteca</Link>}
      {action === "logout" && ["editor","admin"].includes(role) && <Link className="block text-teal-800 underline" href="/admin">Painel editorial</Link>}
      <p role="status" className="text-sm text-slate-700">{message}</p>
      <form key={action} onSubmit={submit}>
        <fieldset disabled={busy} className="grid min-w-0 gap-5">
          {action !== "logout" && action !== "reset" &&
            <label className="grid gap-2">E-mail<input required name="email" type="email" autoComplete="username" /></label>}
          {action === "reset" &&
            <label className="grid gap-2">Código de recuperação<input required name="token" autoComplete="one-time-code" /></label>}
          {action !== "logout" && action !== "recovery" &&
            <label className="grid gap-2">{action === "reset" ? "Nova senha" : "Senha"}
              <input required type="password" minLength={12} maxLength={128} name="password" autoComplete={action === "login" ? "current-password" : "new-password"}/>
              <span className="text-sm text-slate-600">Use de 12 a 128 caracteres.</span>
            </label>}
          <button className="action disabled:opacity-60">{titles[action]}</button>
          {action !== "logout" && <div className="flex flex-wrap justify-between gap-3 text-teal-800 underline">
            {action === "login" ? <>
              <button type="button" onClick={()=>change("register")}>Criar conta</button>
              <button type="button" onClick={()=>change("recovery")}>Esqueci minha senha</button>
            </> : <button type="button" onClick={()=>change("login")}>Voltar para entrar</button>}
            {action === "recovery" && <button type="button" onClick={()=>change("reset")}>Já tenho o código</button>}
          </div>}
        </fieldset>
      </form>
    </Card>
  </main>;
}
