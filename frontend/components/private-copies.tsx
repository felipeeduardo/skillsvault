"use client";

import Link from "next/link";
import {useEffect,useState,type FormEvent} from "react";
import {Card} from "@/components/ui/card";

type Kind="markdown"|"prompt"|"context";
type Summary={id:string;name:string;kind:Kind;slug:string;version:string;revision:number;revoked:boolean};
type Detail=Summary & {content:string};
type Source={slug:string;version:string;title:string};
const labels={markdown:"Markdown",prompt:"Prompt",context:"Contexto"};

async function call<T>(path:string,method="GET",body?:unknown,signal?:AbortSignal):Promise<T>{
  const response=await fetch("/api/copies"+path,{
    method,signal,cache:"no-store",headers:{"Content-Type":"application/json","X-SkillVault":"1"},
    body:body ? JSON.stringify(body):undefined,
  });
  if(response.status===401) throw new Error("Entre na sua conta para acessar as cópias privadas.");
  if(!response.ok){
    const error=await response.json();
    throw new Error(typeof error.detail==="string" ? error.detail : "Não foi possível concluir a operação.");
  }
  return response.status===204 ? undefined as T : response.json();
}

export function SaveCopy({source,content,kind,parameters={}}:{
  source:Source;content:string;kind:Kind;parameters?:Record<string,unknown>;
}){
  const [message,setMessage]=useState("");
  const [pending,setPending]=useState(false);
  async function submit(event:FormEvent<HTMLFormElement>){
    event.preventDefault();
    const name=new FormData(event.currentTarget).get("name");
    setPending(true);
    try{
      await call("", "POST",{slug:source.slug,version:source.version,name,kind,content,parameters});
      setMessage("Cópia salva na sua biblioteca.");
    }catch(error){setMessage((error as Error).message);}
    finally{setPending(false);}
  }
  return <details className="mt-4 rounded-xl border border-slate-200 bg-white p-4">
    <summary className="cursor-pointer font-medium text-teal-800">Salvar cópia privada</summary>
    <form onSubmit={submit} className="mt-4 grid gap-3" onChange={()=>setMessage("")}>
      <label className="grid gap-2">Nome da cópia<input name="name" required maxLength={120} defaultValue={source.title.slice(0,120)}/></label>
      <p className="text-sm text-slate-600">O texto e os parâmetros serão salvos na sua conta. Remova dados sensíveis antes de salvar.</p>
      <button className="action" disabled={pending || !content.trim()}>Salvar na biblioteca</button>
      <p role="status">{message}</p>
      <div className="flex flex-wrap gap-4 text-teal-800 underline"><Link href="/library">Minha biblioteca</Link>
        <Link href="/login" target="_blank" rel="noopener">Entrar em outra aba</Link></div>
    </form>
  </details>;
}

export function PrivateCopies(){
  const [rows,setRows]=useState<Summary[]>([]);
  const [item,setItem]=useState<Detail>();
  const [message,setMessage]=useState("");
  const [busy,setBusy]=useState(false);
  const [offset,setOffset]=useState(0);
  const [refresh,setRefresh]=useState(0);
  const size=10;
  useEffect(()=>{
    const controller=new AbortController();
    call<Summary[]>("?limit=11&offset="+offset,"GET",undefined,controller.signal)
      .then(setRows).catch(e=>{if(!controller.signal.aborted)setMessage(e.message);});
    return ()=>controller.abort();
  },[offset,refresh]);

  async function run(task:()=>Promise<void>){
    setBusy(true);
    setMessage("");
    try{await task();}catch(error){setMessage((error as Error).message);}
    finally{setBusy(false);}
  }

  function save(event:FormEvent<HTMLFormElement>){
    event.preventDefault();
    if(!item)return;
    const data=new FormData(event.currentTarget);
    void run(async()=>{
      const next=await call<Detail>("/"+item.id,"PATCH",{revision:item.revision,name:data.get("name"),content:data.get("content")});
      setItem(next);
      setOffset(0);
      setRefresh(n=>n+1);
      setMessage("Alterações salvas.");
    });
  }

  function remove(row:Summary){
    if(!window.confirm("Excluir definitivamente a cópia “"+row.name+"”? A skill original será preservada.")) return;
    void run(async()=>{
      await call("/"+row.id+"?revision="+row.revision,"DELETE");
      setItem(undefined);
      if(rows.length===1)setOffset(n=>Math.max(0,n-size));
      setRefresh(n=>n+1);
      setMessage("Cópia excluída.");
    });
  }

  return <section className="space-y-4">
    <h2 className="text-xl font-semibold">Cópias privadas</h2>
    {!rows.length && !item && <p>Use “Salvar cópia privada” no Builder, no editor ou em um contexto com skill.</p>}
    {!item && rows.slice(0,size).map(row=><Card key={row.id} className="flex flex-wrap items-center justify-between gap-4 p-5">
      <div className="min-w-0 break-words"><h3 className="font-semibold">{row.name}</h3>
        <p className="text-sm text-slate-600">{labels[row.kind]} · {row.slug} v{row.version} · revisão {row.revision}</p>
        {row.revoked && <p className="text-red-800">Origem revogada. Exportação bloqueada.</p>}
      </div>
      <div className="flex flex-wrap gap-4">
        <button className="cursor-pointer text-teal-800 underline" disabled={busy} onClick={()=>run(async()=>setItem(await call<Detail>("/"+row.id)))}>Abrir</button>
        {!row.revoked && <a className="text-teal-800 underline" href={"/api/copies/"+row.id+"/export"}>Exportar</a>}
        <button className="cursor-pointer text-red-800 underline" disabled={busy} onClick={()=>remove(row)}>Excluir</button>
      </div>
    </Card>)}
    {!item && <nav className="flex gap-4 text-teal-800 underline">
      {offset>0 && <button onClick={()=>setOffset(offset-size)}>Anterior</button>}
      {rows.length>size && <button onClick={()=>setOffset(offset+size)}>Próxima</button>}
    </nav>}
    {item && <Card className="p-5">
      <form key={item.id+":"+item.revision} onSubmit={save}>
        <fieldset disabled={busy} className="grid min-w-0 gap-4">
          <legend className="mb-3 font-semibold">{item.slug} v{item.version} · revisão {item.revision}</legend>
          <label className="grid gap-1">Nome da cópia<input name="name" required maxLength={120} defaultValue={item.name}/></label>
          <label className="grid gap-1">Conteúdo<textarea name="content" className="rounded-lg border border-slate-300 p-3 font-mono text-sm" rows={14} required defaultValue={item.content}/></label>
          <div className="flex gap-4"><button className="action">Salvar alterações</button>
            <button type="button" className="underline" onClick={()=>{setItem(undefined);setMessage("");setRefresh(n=>n+1);}}>Voltar sem salvar</button>
          </div>
        </fieldset>
      </form>
    </Card>}
    <p role="status">{message}</p>
  </section>;
}
