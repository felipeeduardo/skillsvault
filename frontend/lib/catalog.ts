export const api = process.env.API_URL ?? "http://127.0.0.1:8000/api/v1";
export type Category = { name: string; slug: string };
export type Skill = {
  skill_id: string;
  description: string;
  category: string;
  markdown: string;
  manifest: {
    slug: string; title: string; version: string; license: string; author: string;
    parameters: Parameter[];
    type: string; difficulty: string; usage_examples: string[]; limitations: string[];
    permissions: string[]; compatibility: Record<string, string>[];
    dependencies: Record<string, unknown>[];
  };
};
export async function get<T>(path: string): Promise<T | null> {
  const response = await fetch(api + path, { cache: "no-store", signal: AbortSignal.timeout(5000) });
  if (response.status === 404) return null;
  if (!response.ok) throw new Error("Catálogo indisponível");
  return response.json();
}

export type Parameter = {
  key: string;
  label: string;
  type: "string" | "enum" | "integer" | "boolean";
  required: boolean;
  default: string | number | boolean | null;
  choices: string[];
  max_length: number | null;
  minimum: number | null;
  maximum: number | null;
};
