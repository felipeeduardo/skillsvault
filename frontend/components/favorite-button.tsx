"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { changeFavorite, favorites } from "@/lib/favorites";

export function FavoriteButton({id}: {id:string}) {
  const [saved,setSaved] = useState<boolean | null>();
  const [busy,setBusy] = useState(false);
  const [error,setError] = useState(false);

  useEffect(() => {
    const controller = new AbortController();
    favorites("skill_id="+id,controller.signal)
      .then(items => setSaved(items === null ? null : items.length > 0))
      .catch(() => { if (!controller.signal.aborted) setError(true); });
    return () => controller.abort();
  },[id]);

  async function toggle() {
    setBusy(true);
    setError(false);
    try {
      setSaved(await changeFavorite(id,!saved) ? !saved : null);
    } catch {
      setError(true);
    } finally {
      setBusy(false);
    }
  }

  if (saved === null) return <Link className="text-teal-800 underline" href="/login">Entre para adicionar aos favoritos</Link>;
  return <div className="flex flex-wrap items-center gap-4">
    {saved !== undefined && <button className="action" disabled={busy} aria-pressed={saved} onClick={toggle}>
      {saved ? "★ Remover dos favoritos" : "☆ Adicionar aos favoritos"}
    </button>}
    <Link className="text-teal-800 underline" href="/library">Minha biblioteca</Link>
    {error && <p role="alert">Falha ao acessar os favoritos. Recarregue a página.</p>}
  </div>;
}
