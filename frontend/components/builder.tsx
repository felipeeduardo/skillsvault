"use client";

import {useState, type FormEvent} from "react";
import type {Parameter} from "@/lib/catalog";
import {SaveCopy} from "@/components/private-copies";
import {Card} from "@/components/ui/card";

export function Field({field,error,prefix=""}:{field:Parameter;error?:string;prefix?:string}) {
  const attributes = {
    id:prefix+field.key, name:prefix+field.key, required:field.required,
    defaultValue:String(field.default ?? ""),
    "aria-invalid":!!error, "aria-describedby":error ? prefix+field.key+"-error" : undefined,
  };
  return <div className="grid gap-2">
    <label className="font-medium" htmlFor={prefix+field.key}>{field.label}{field.required ? " *" : ""}</label>
    {field.type==="string" ? <input {...attributes} type="text" maxLength={field.max_length??4000}/> :
      field.type==="integer" ? <input {...attributes} type="number" step={1} min={field.minimum??-2147483648} max={field.maximum??2147483647}/> :
      <select {...attributes}>
        <option value="">Selecione uma opção</option>
        {field.type==="boolean" ? <><option value="true">Sim</option><option value="false">Não</option></> :
          field.choices.map(c=><option key={c} value={c}>{c}</option>)}
      </select>}
    {error && <span className="text-red-800" id={prefix+field.key+"-error"}>{error}</span>}
  </div>;
}

export function fieldValues(fields:Parameter[],data:FormData,prefix="") {
    return Object.fromEntries(fields.map(field=>{
      const raw=String(data.get(prefix+field.key)??"");
      const value=raw==="" ? null : field.type==="integer" ? Number(raw) : field.type==="boolean" ? raw==="true" : raw;
      return [field.key,value];
    }));
}

export function Builder({fields,path,source}:{fields:Parameter[];path:string;source?:{title:string;slug:string;version:string}}) {
  const [parameters,setParameters]=useState<Record<string,unknown>>({});
  const [preview,setPreview]=useState("");
  const [busy,setBusy]=useState(false);
  const [errors,setErrors]=useState<Record<string,string>>({});
  const [notice,setNotice]=useState("");

  function clear(){
    setPreview(""); setErrors({}); setNotice("");
  }

  async function submit(event:FormEvent<HTMLFormElement>){
    event.preventDefault();
    const data=new FormData(event.currentTarget);
    const values=fieldValues(fields,data);
    clear();
    setBusy(true);
    try {
      const result=await fetch("/api/preview/"+path,{
        method:"POST", headers:{"Content-Type":"application/json"},
        body:JSON.stringify({values}),cache:"no-store",
      });
      if(result.status===404) {setNotice("Esta versão não está disponível. Volte ao catálogo."); return;}
      const body=await result.json();
      if(result.status===422){
        const details=body.detail;
        if(details && typeof details==="object" && !Array.isArray(details)) setErrors(details);
        setNotice(details?._form || "Confira os campos indicados.");
      } else if(result.ok) {
        setParameters(values);
        setPreview(body.text);
        setNotice("Prévia atualizada.");
      } else throw new Error();
    } catch {setNotice("Não foi possível gerar a prévia. Tente novamente.");}
    finally {setBusy(false);}
  }

  async function copy(){
    try {await navigator.clipboard.writeText(preview); setNotice("Prompt copiado.");}
    catch {setNotice("Selecione o texto da prévia e copie manualmente.");}
  }

  return <div className="grid items-start gap-6 lg:grid-cols-2">
    <Card className="p-6">
      <form onSubmit={submit} onChange={clear} onReset={clear} autoComplete="off">
        <fieldset disabled={busy} className="grid min-w-0 gap-5">
          <legend className="mb-3 text-xl font-semibold">Preferências</legend>
          {fields.length ? <p className="text-sm text-slate-600">* Campo obrigatório. Não inclua senhas ou informações privadas.</p> :
            <p>Esta versão não tem campos personalizáveis. Você pode conferir e copiar as instruções originais.</p>}
          {fields.map(field=><Field key={field.key} field={field} error={errors[field.key]}/>)}
          <div className="flex flex-wrap gap-4">
            <button className="action" type="submit">{busy?"Gerando…":"Gerar prévia"}</button>
            {!!fields.length && <button type="reset" className="cursor-pointer text-teal-800 underline">Restaurar padrões</button>}
          </div>
        </fieldset>
      </form>
    </Card>
    <Card className="min-w-0 space-y-4 p-6">
      <h2 className="text-xl font-semibold">Prévia do prompt</h2>
      <p role="status" className="text-sm text-slate-600">{notice || "Gere uma prévia para conferir o texto antes de copiar."}</p>
      {preview && <>
        <pre className="max-h-[60vh] overflow-auto whitespace-pre-wrap rounded-lg bg-slate-50 p-4 font-sans leading-relaxed [overflow-wrap:anywhere]">{preview}</pre>
        <button className="action" onClick={copy}>Copiar prompt</button>
        {source && <SaveCopy source={source} content={preview} kind="prompt" parameters={parameters}/>}
      </>}
    </Card>
  </div>;
}
