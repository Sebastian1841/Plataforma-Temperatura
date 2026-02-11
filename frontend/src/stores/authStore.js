import { reactive, readonly } from "vue"

const state = reactive({
  user: JSON.parse(localStorage.getItem("user")) || null
})

function setUser(user) {
  state.user = user
  localStorage.setItem("user", JSON.stringify(user))
}

function logout() {
  state.user = null
  localStorage.removeItem("user")
}

// 🔐 FIX: el rol es un OBJETO → usar role.key
function isAdmin() {
  return state.user?.role?.key === "admin"
}

function isLogged() {
  return !!state.user
}

export const authStore = {
  state: readonly(state),
  setUser,
  logout,
  isAdmin,
  isLogged
}
