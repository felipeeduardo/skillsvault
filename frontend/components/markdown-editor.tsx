"use client";

import { useEffect, useRef, useState } from "react";
import {SaveCopy} from "@/components/private-copies";
import { Card } from "@/components/ui/card";

type Preview = {name: string; description: string; html: string};
type Problem = {message: string; line?: number};

function frame(html: string) {
  return `<!doctype html><html lang="pt-BR"><head>
    <meta charset="utf-8">
    <meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
    <style>
      body{margin:0 12px 20px 0;font:16px/1.65 system-ui;color:#172033;overflow-wrap:anywhere}
      h1,h2,h3{line-height:1.25;letter-spacing:-.025em}h1{font-size:1.65rem}h2{font-size:1.25rem}
      blockquote{border-left:3px solid #0f766e;margin:1rem 0;padding-left:1rem;color:#475569}
      pre,code{background:#f1f5f9}pre{overflow:auto;padding:12px}
      table{border-collapse:collapse;width:100%;font-size:.9rem}td,th{padding:6px;border:1px solid #cbd5e1}
      th{background:#f0fdfa}
    </style></head><body>${html}</body></html>`;
}

export function MarkdownEditor({original,origin}:{original:string;origin:{title:string;slug:string;version:string}}) {
  const [source,setSource]=useState(original);
  const [preview,setPreview]=useState<Preview>();
  const [problem,setProblem]=useState<Problem>();
  const [notice,setNotice]=useState("");
  const [busy,setBusy]=useState(false);
  const editor=useRef<HTMLTextAreaElement>(null);
  const active=useRef<AbortController | null>(null);

  async function validate(markdown:string) {
    active.current?.abort();
    const controller=new AbortController();
    active.current=controller;
    setBusy(true);
    setNotice("");
    setProblem(undefined);
    try {
      const response=await fetch("/api/preview/editor",{
        method:"POST",headers:{"Content-Type":"application/json"},
        body:JSON.stringify({markdown}),signal:controller.signal,cache:"no-store",
      });
      const result=await response.json();
      if(controller.signal.aborted) return;
      if(response.ok) {
        setPreview(result);
        setNotice("Cabeçalho válido. Prévia atualizada.");
      } else if(response.status===422) {
        setProblem(result.detail?.message ? result.detail : {message:"Confira o tamanho e o formato do documento."});
      } else throw new Error();
    } catch {
      if(!controller.signal.aborted) setProblem({message:"Falha ao gerar a prévia. Tente novamente."});
    } finally {
      if(!controller.signal.aborted) setBusy(false);
    }
  }

  useEffect(()=>{
    const timer=setTimeout(()=>void validate(original),0);
    return ()=>{clearTimeout(timer);active.current?.abort();};
  },[original]);

  function edit(value:string) {
    active.current?.abort();
    setSource(value);
    setBusy(false);
    setPreview(undefined);
    setProblem(undefined);
    setNotice("Texto alterado. Valide para conferir a prévia.");
  }

  function restore() {
    if (!window.confirm("Descartar as alterações desta página e restaurar o original?")) return;
    edit(original);
    void validate(original);
  }

  function locate(line:number) {
    const field=editor.current;
    if (!field) return;
    const lines=field.value.split("\n");
    const start=lines.slice(0,line-1).reduce((n,s)=>n+s.length+1,0);
    field.focus();
    field.setSelectionRange(start,start+(lines[line-1]?.length??0));
  }

  async function copy() {
    try {
      await navigator.clipboard.writeText(source);
      setNotice("Markdown copiado com o cabeçalho YAML.");
    } catch {
      editor.current?.select();
      setNotice("Texto selecionado. Use o comando de copiar do seu dispositivo.");
    }
  }

  return <>
    <div className="flex flex-wrap items-center gap-4">
      <button type="button" className="action" disabled={busy} onClick={()=>validate(source)}>{busy?"Validando…":"Validar e visualizar"}</button>
      <button type="button" className="cursor-pointer font-medium text-teal-800 disabled:cursor-default disabled:text-slate-400" disabled={!preview || busy} onClick={copy}>Copiar Markdown</button>
      <button type="button" className="cursor-pointer underline disabled:text-slate-400" disabled={source===original} onClick={restore}>Restaurar original</button>
    </div>
    {preview && !busy && <SaveCopy source={origin} content={source} kind="markdown"/>}
    <p role="status" className="text-sm text-slate-700">{notice}</p>
    {problem && <div role="alert" className="rounded-lg bg-red-50 p-4 text-red-900">
      {problem.message} {problem.line && <button type="button" className="underline" onClick={()=>locate(problem.line!)}>Ir à linha {problem.line}</button>}
    </div>}
    <div className="grid gap-5 lg:grid-cols-2">
      <Card className="min-w-0 space-y-3 p-5">
        <label htmlFor="source" className="block text-lg font-semibold">SKILL.md</label>
        <p id="hint" className="text-sm text-slate-600">Mantenha name e description entre duas linhas com ---.</p>
        <textarea ref={editor} id="source" aria-describedby="hint" aria-invalid={!!problem} spellCheck={false}
          className="h-[55vh] min-h-80 w-full resize-y rounded-lg border border-slate-300 bg-slate-50 p-3 font-mono text-sm leading-6"
          value={source} onChange={event=>edit(event.target.value)}/>
      </Card>
      <Card className="min-w-0 space-y-3 p-5">
        <h2 className="text-lg font-semibold">Prévia</h2>
        <p className="text-sm text-slate-600">HTML, links e imagens ficam inativos. Copiar preserva o texto original desses elementos.</p>
        {preview && <><details className="break-words text-sm">
          <summary className="cursor-pointer font-medium text-teal-800">{preview.name}</summary>
          <p>{preview.description}</p>
        </details>
        <iframe sandbox="" referrerPolicy="no-referrer" title="Prévia segura das instruções" className="h-[50vh] min-h-72 w-full" srcDoc={frame(preview.html)}/></>}
      </Card>
    </div>
  </>;
}
