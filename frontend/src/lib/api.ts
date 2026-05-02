import type { LensDetail, LensListItem, Source } from "./types";

export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api";

async function getJson<T>(path: string): Promise<T> {
  const res = await fetch(`${API_BASE_URL}${path}`);
  if (!res.ok) {
    throw new Error(`API ${res.status}: ${res.statusText}`);
  }
  return res.json() as Promise<T>;
}

export function getLenses(params: URLSearchParams): Promise<LensListItem[]> {
  const query = params.toString();
  return getJson<LensListItem[]>(`/lenses/${query ? `?${query}` : ""}`);
}

export function getLens(id: string): Promise<LensDetail> {
  return getJson<LensDetail>(`/lenses/${id}/`);
}

export function getSources(): Promise<Source[]> {
  return getJson<Source[]>("/sources/");
}
