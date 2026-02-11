const API_URL = import.meta.env.VITE_API_URL

export async function apiFetch(path, options = {}) {
  const user = JSON.parse(localStorage.getItem("user"))

  const headers = {
    "Content-Type": "application/json",
    ...(user?.username ? { "X-User": user.username } : {}),
    ...(options.headers || {})
  }

  const res = await fetch(`${API_URL}${path}`, {
    ...options,
    headers
  })

  return res
}
