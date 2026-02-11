import { apiFetch } from "./api"

export async function login(username, password) {
  const res = await apiFetch("/auth/login", {
    method: "POST",
    body: JSON.stringify({ username, password }),
  })

  if (!res.ok) {
    throw new Error("Credenciales inválidas")
  }

  return res.json()
}
