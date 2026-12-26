"use client";

import {PrivateCopies} from "@/components/private-copies";
import Link from "next/link";
import { useEffect, useState } from "react";
import { Card } from "@/components/ui/card";
import { changeFavorite, favorites, type Favorite } from "@/lib/favorites";

const size = 12;

export default function Library() {
  const [items,setItems] = useState<Favorite[] | null>();
  const [offset,setOffset] = useState(0);
  const [message,setMessage] = useState("");
  const [pending,setPending] = useState(false);
  const [revision,setRevision] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    favorites("limit="+(size+1)+"&offset="+offset,controller.signal)
      .then(setItems)
      .catch(() => { if (!controller.signal.aborted) setMessage("Não foi possível abrir sua biblioteca. Recarregue a página."); });
    return () => controller.abort();
  },[offset,revision]);

  function page(next:number) {
    setOffset(next);
    setMessage("");
  }

  async function remove(item:Favorite) {
    setPending(true);
    try {
      if (!await changeFavorite(item.skill_id,false)) {
        setItems(null);
        setMessage("");
        return;
      }
      page(items?.length===1 ? Math.max(0,offset-size) : offset);
      setMessage(item.title+" saiu dos favoritos.");
      setRevision(r=>r+1);
    } catch {
      setMessage("Não foi possível remover. Tente novamente.");
    } finally {
      setPending(false);
    }
  }

  return <main className="mx-auto max-w-5xl space-y-6 px-6 py-12">
    <nav className="flex justify-between text-teal-800 underline"><Link href="/skills">← Catálogo</Link><Link href="/login">Minha conta</Link></nav>
    <h1 className="text-4xl font-bold tracking-tight">Minha biblioteca</h1>
    <p role="status">{message || (items === undefined ? "Carregando favoritos…" : "")}</p>
    {items === null ? <Card className="space-y-5 p-7">
      <p>Entre na sua conta para acessar sua biblioteca.</p><Link className="action" href="/login">Entrar</Link>
    </Card> : items && <>
      <PrivateCopies/>
      <h2 className="text-xl font-semibold">Favoritos</h2>
      {!items.length && <Card className="space-y-5 p-7">
        <p>Abra uma skill no catálogo e selecione “Adicionar aos favoritos” para encontrá-la aqui.</p>
        <Link className="action" href="/skills">Explorar catálogo</Link>
      </Card>}
      <div className="grid gap-5 md:grid-cols-2">
        {items.slice(0,size).map(item=><Card key={item.skill_id} className="space-y-3 p-6">
          <h3 className="text-xl font-semibold"><Link className="text-teal-800 underline" href={"/skills/"+item.slug}>{item.title}</Link></h3>
          <p className="text-sm">Versão {item.version}</p><p>{item.description}</p>
          <button disabled={pending} className="cursor-pointer underline" aria-label={"Remover dos favoritos: "+item.title} onClick={()=>remove(item)}>Remover dos favoritos</button>
        </Card>)}
      </div>
      <nav className="flex gap-5 text-teal-800 underline">
        {offset>0 && <button disabled={pending} onClick={()=>page(offset-size)}>Anterior</button>}
        {items.length>size && <button disabled={pending} onClick={()=>page(offset+size)}>Próxima</button>}
      </nav>
    </>}
  </main>;
}
