import { apiFetch } from "@/services/api"

export async function getDashboardKpis() {
  const res = await apiFetch("/dashboard/kpis")

  if (!res.ok) {
    throw new Error("Error obteniendo KPIs del dashboard")
  }

  return await res.json()
}
