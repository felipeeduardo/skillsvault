"use client";

import {useState,type FormEvent} from "react";
import {Field,fieldValues} from "@/components/builder";
import {SaveCopy} from "@/components/private-copies";
import {Card} from "@/components/ui/card";
import type {Skill} from "@/lib/catalog";

const blocks = [
  ["profile","Perfil e preferências","Ex.: sou iniciante e prefiro explicações simples."],
  ["inputs","Material de referência","Cole apenas os trechos necessários. Não inclua senhas ou dados pessoais."],
  ["constraints","Restrições","Ex.: use somente as notas e não envie mensagens."],
  ["output","Formato da resposta","Ex.: tabela com ação, responsável e prazo."],
  ["questions","O que precisa de confirmação?","Ex.: pergunte se houver datas conflitantes."],
] as const;

export function ContextStudio({skill}:{skill?:Skill["manifest"]}) {
  const [parameters,setParameters]=useState<Record<string,unknown>>({});
  const [preview,setPreview]=useState("");
  const [edited,setEdited]=useState(false);
  const [pending,setPending]=useState(false);
  const [message,setMessage]=useState("");
  const [errors,setErrors]=useState<Record<string,string>>({});
  const [useSkill,setUseSkill]=useState(!!skill);
  const [stale,setStale]=useState(false);

  function changed(){
    setErrors({});
    setMessage("");
    if(preview) setStale(true);
  }

  async function submit(event:FormEvent<HTMLFormElement>){
    event.preventDefault();
    if(edited && !window.confirm("Substituir as alterações manuais da prévia pelo novo contexto?")) return;
    const form=new FormData(event.currentTarget);
    const objective=String(form.get("objective")??"").trim();
    if(!objective){setMessage("Descreva o objetivo da tarefa.");return;}
    const data=Object.fromEntries(blocks.map(([key])=>[key,form.get(key)]).filter(([,value])=>value));
    const source=skill && useSkill ? {
      slug:skill.slug,version:skill.version,values:fieldValues(skill.parameters,form,"param-"),
    } : undefined;
    setPending(true);
    setErrors({});
    setMessage("");
    try {
      const res=await fetch("/api/preview/context",{
        method:"POST",headers:{"Content-Type":"application/json"},
        body:JSON.stringify({...data,objective,skill:source}),cache:"no-store",
      });
      const body=await res.json();
      if(res.status===404){setMessage("Esta versão não está mais disponível. Desmarque a skill ou volte ao catálogo.");return;}
      if(res.status===422){
        if(typeof body.detail==="object" && body.detail) setErrors(body.detail);
        setMessage("Confira os campos e o limite de 4.000 caracteres por bloco.");
        return;
      }
      if(!res.ok) throw new Error();
      setParameters(source?.values??{});
      setPreview(body.text);
      setEdited(false);
      setStale(false);
      setMessage("Contexto pronto para revisão.");
    } catch {setMessage("Não foi possível montar o contexto. Tente novamente.");}
    finally {setPending(false);}
  }

  async function copy(){
    try {await navigator.clipboard.writeText(preview);setMessage("Contexto copiado.");}
    catch {setMessage("Selecione o texto da prévia e copie manualmente.");}
  }

  function download(){
    const url=URL.createObjectURL(new Blob([preview],{type:"text/markdown;charset=utf-8"}));
    const link=document.createElement("a");
    link.href=url;
    link.download="contexto.md";
    link.click();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
  }

  const disabled=!preview.trim() || pending || stale;
  return <div className="grid items-start gap-6 lg:grid-cols-2">
    <Card className="p-6">
      <form onSubmit={submit} onChange={changed} autoComplete="off">
        <fieldset disabled={pending} className="grid min-w-0 gap-5">
          <label className="grid gap-2 font-semibold">Objetivo (obrigatório)
            <textarea name="objective" required maxLength={4000} rows={3} className="rounded-lg border border-slate-300 p-3 font-normal" placeholder="Ex.: transforme as notas de uma reunião em um plano de ação."/>
          </label>
          {skill && <div className="grid gap-4 rounded-lg bg-teal-50 p-4">
            <label className="flex items-center gap-3 font-medium text-teal-950">
              <input type="checkbox" checked={useSkill} onChange={e=>setUseSkill(e.target.checked)}/>
              Incluir {skill.title} · v{skill.version}
            </label>
            {useSkill && skill.parameters.map(field=><Field key={field.key} prefix="param-" field={field} error={errors[field.key]}/>)}
          </div>}
          <div>
            <h2 className="font-semibold">Blocos opcionais</h2>
            <p className="text-sm text-slate-600">Deixe em branco para omitir. Cada bloco aceita até 4.000 caracteres.</p>
          </div>
          {blocks.map(([key,title,hint])=><label key={key} className="grid gap-1 font-medium">{title}
            <textarea className="rounded-lg border border-slate-300 p-3 font-normal" rows={key==="inputs"?4:2} name={key} maxLength={4000} placeholder={hint}/>
          </label>)}
          <p className="text-sm text-slate-600">A API local organiza o texto sem enviá-lo a uma IA. Nada é salvo automaticamente. Evite informações sensíveis.</p>
          <button className="action">{pending?"Preparando…":preview?"Atualizar contexto":"Gerar contexto"}</button>
        </fieldset>
      </form>
    </Card>
    <Card className="min-w-0 space-y-4 p-6 lg:sticky lg:top-5">
      <label htmlFor="context-preview" className="block text-xl font-semibold">Prévia editável</label>
      <p role="status" className="text-sm text-slate-700">{message || (stale?"O formulário mudou. Atualize o contexto antes de exportar.":"Você pode ajustar o Markdown antes de copiar ou baixar.")}</p>
      <textarea id="context-preview" disabled={pending || (!preview && !edited)} value={preview}
        onChange={e=>{setPreview(e.target.value);setEdited(true);setMessage("");}}
        placeholder="O contexto aparecerá aqui." className="h-[45vh] min-h-64 w-full rounded-lg border border-slate-300 bg-slate-50 p-4 font-mono text-sm leading-6"/>
      <div className="flex flex-wrap gap-4">
        <button className="action disabled:opacity-50" disabled={disabled} onClick={copy}>Copiar contexto</button>
        <button className="cursor-pointer text-teal-800 underline disabled:text-slate-400" disabled={disabled} onClick={download}>Baixar Markdown</button>
      </div>
      {skill && useSkill && !disabled && <SaveCopy source={skill} content={preview} kind="context" parameters={parameters}/>}
    </Card>
  </div>;
}
