export type Favorite = {
  skill_id: string;
  slug: string;
  title: string;
  description: string;
  version: string;
};

export async function favorites(query: string, signal?: AbortSignal): Promise<Favorite[] | null> {
  const response = await fetch("/api/favorites?" + query, {cache:"no-store", signal});
  if (response.status === 401) return null;
  if (!response.ok) throw new Error("Não foi possível carregar os favoritos.");
  return response.json();
}

export async function changeFavorite(id: string, save: boolean) {
  const response = await fetch("/api/favorites" + (save ? "" : "/" + id), {
    method: save ? "POST" : "DELETE",
    headers: {"Content-Type":"application/json", "X-SkillVault":"1"},
    body: JSON.stringify(save ? {skill_id:id} : {}),
  });
  if (response.status === 401) return false;
  if (!response.ok) throw new Error("Não foi possível atualizar o favorito.");
  return true;
}
