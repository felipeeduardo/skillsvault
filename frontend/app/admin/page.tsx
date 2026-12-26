"use client";

import Link from "next/link";
import {useEffect, useState, type FormEvent} from "react";
import {Card} from "@/components/ui/card";

type Version = {id:string; title:string; version:string; status:string};
type EventRow = {id:string; action:string; result:string; actor_id:string|null; target_id:string; created_at:string};
const states: Record<string,string> = {draft:"Rascunho", review:"Em revisão", published:"Publicada", archived:"Arquivada", revoked:"Revogada"};
const actions: Record<string,string> = {review:"Solicitar revisão", publish:"Publicar", archive:"Arquivar", revoke:"Revogar"};
const options: Record<string,string[]> = {draft:["review","archive"],review:["publish","archive"],published:["archive","revoke"],archived:[],revoked:[]};

async function request<T>(path:string, body?:unknown):Promise<T> {
  const response = await fetch("/api/"+path, {
    cache:"no-store", method:body ? "POST":"GET",
    headers:{"Content-Type":"application/json","X-SkillVault":"1"},
    body:body ? JSON.stringify(body):undefined,
  });
  if (response.status===401) throw new Error("Entre com sua conta editorial.");
  if (response.status===403) throw new Error("Acesso restrito à equipe editorial.");
  if (!response.ok) throw new Error((await response.json()).detail || "Falha na operação.");
  return response.status===204 ? undefined as T : response.json();
}

async function fetchPanel() {
  const profile = await request<{role:string}>("account/me");
  const rows = await request<Version[]>("admin/skills");
  const audit = profile.role === "admin" ? await request<EventRow[]>("admin/audit") : [];
  return {role: profile.role, rows, audit};
}

export default function Admin() {
  const [role,setRole]=useState("");
  const [versions,setVersions]=useState<Version[]>([]);
  const [events,setEvents]=useState<EventRow[]>([]);
  const [selected,setSelected]=useState<Version>();
  const [files,setFiles]=useState<Record<string,string>>({});
  const [notice,setNotice]=useState("");
  const [busy,setBusy]=useState(true);

  function display(panel: Awaited<ReturnType<typeof fetchPanel>>) {
    setRole(panel.role);
    setVersions(panel.rows);
    setEvents(panel.audit);
  }
  async function run(task:()=>Promise<void>){
    setBusy(true);
    setNotice("");
    try { await task(); }
    catch(error){ setNotice(error instanceof Error ? error.message : "Não foi possível concluir."); }
    finally { setBusy(false); }
  }
  useEffect(()=>{ void fetchPanel().then(display).catch((e: Error)=>setNotice(e.message)).finally(()=>setBusy(false)); },[]);

  function create(event:FormEvent<HTMLFormElement>){
    event.preventDefault();
    const form=event.currentTarget;
    const data=new FormData(form);
    void run(async()=>{
      const markdown=String(data.get("markdown"));
      const raw=String(data.get("manifest"));
      let slug;
      try {slug=JSON.parse(raw).slug;} catch {throw new Error("Confira a sintaxe do JSON.");}
      await request("admin/skills",{slug,category_name:data.get("category"),files:{"SKILL.md":markdown,"skillvault.json":raw}});
      form.reset();
      setSelected(undefined);
      display(await fetchPanel());
      setNotice("Rascunho salvo. Abra a versão para conferir os arquivos.");
    });
  }

  function change(row:Version,action:string){
    if(!window.confirm(actions[action]+" — "+row.title+" v"+row.version+"?")) return;
    void run(async()=>{
      await request("admin/versions/"+row.id+"/"+action,{});
      setSelected(undefined);
      display(await fetchPanel());
      setNotice("Estado atualizado.");
    });
  }

  return <main className="mx-auto max-w-6xl space-y-6 px-5 py-10">
    <nav className="flex justify-between text-teal-800 underline"><Link href="/skills">Catálogo</Link><Link href="/login">Minha conta</Link></nav>
    <h1 className="text-4xl font-bold tracking-tight">Painel editorial</h1>
    <p role="status">{busy ? "Aguarde…" : notice}</p>
    {role && <>
      <Card className="p-6"><details>
        <summary className="cursor-pointer font-semibold">Cadastrar skill ou nova versão</summary>
        <p className="my-4">Cole os dois arquivos de um pacote sem anexos. Para corrigir uma versão cadastrada, use um novo número de versão.</p>
        <form onSubmit={create}>
          <fieldset disabled={busy} className="grid min-w-0 gap-4">
            <label className="grid gap-1">Nome da categoria, se for nova<input name="category" maxLength={120}/></label>
            <div className="grid gap-4 md:grid-cols-2">{["manifest","markdown"].map(name=>
              <label className="grid min-w-0 gap-1" key={name}>{name==="manifest"?"skillvault.json":"SKILL.md"}
                <textarea required name={name} spellCheck={false} rows={12} className="rounded-lg border p-3 font-mono text-sm"/>
              </label>)}</div>
            <button className="action justify-self-start">Salvar rascunho</button>
          </fieldset>
        </form>
      </details></Card>
      <div className="grid items-start gap-5 md:grid-cols-[1fr_2fr]">
        <section><h2 className="mb-3 text-xl font-semibold">Versões</h2>
          {!versions.length && <p>Nenhuma versão cadastrada.</p>}
          {versions.map(row=><button type="button" disabled={busy} key={row.id} aria-pressed={selected?.id===row.id}
            className="mb-2 block w-full cursor-pointer rounded-xl border border-slate-200 bg-white p-4 text-left aria-pressed:border-teal-700"
            onClick={()=>void run(async()=>{
              const content=await request<Record<string,string>>("admin/versions/"+row.id);
              setFiles(content); setSelected(row);
            })}>
            <strong>{row.title}</strong><span className="block text-sm text-teal-800">v{row.version} · {states[row.status]}</span>
          </button>)}
        </section>
        <Card className="min-w-0 space-y-4 p-6">{selected ? <>
          <h2 className="text-xl font-semibold">{selected.title} · v{selected.version}</h2>
          {Object.entries(files).map(([path,text])=><details key={path} open><summary className="cursor-pointer font-semibold">{path}</summary>
            <pre className="mt-2 max-h-80 overflow-auto whitespace-pre-wrap break-all rounded-lg bg-slate-50 p-3 text-sm">{text}</pre></details>)}
          {selected.status==="review" && <p>Antes de publicar, confira autoria, licença, segurança, exemplos e compatibilidade. A publicação substitui a versão pública atual.</p>}
          <div className="flex flex-wrap gap-2">{options[selected.status]?.filter(a=>a==="review"||role==="admin").map(a=>
            <button disabled={busy} className="action" key={a} onClick={()=>change(selected,a)}>{actions[a]}</button>)}</div>
        </> : <p>Selecione uma versão para revisar o conteúdo.</p>}</Card>
      </div>
      {role==="admin" && <details><summary className="cursor-pointer font-semibold">Histórico de auditoria</summary>
        {events.map(e=><p key={e.id} className="my-3 break-all border-b pb-3 text-sm">{new Date(e.created_at).toLocaleString("pt-BR")} · {e.action} · {e.result}<br/>Operador {e.actor_id??"local"} · Registro {e.target_id}</p>)}</details>}
    </>}
  </main>;
}
