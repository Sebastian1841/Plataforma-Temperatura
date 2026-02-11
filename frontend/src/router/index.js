import { createRouter, createWebHistory } from "vue-router"

// ==================
// VISTAS
// ==================
import LoginAdmin from "@/views/LoginAdmin.vue"

import DashboardView from "@/views/DashboardView.vue"      // Usuario empresa
import AdminDashboard from "@/views/AdminDashboard.vue"    // Admin

import EmpresasView from "@/views/EmpresasView.vue"
import UsuariosView from "@/views/UsuariosView.vue"
import TemperaturasView from "@/views/TemperaturasView.vue" // 🌡️ TEMPERATURAS

// ==================
// Ruta por defecto según rol + empresa
// ==================
function getDefaultRouteByRole(user) {
  const roleKey = user?.role?.key
  const empresaId = user?.empresa?.id

  // 🛠 ADMIN
  if (roleKey === "admin") {
    return "/admin"
  }

  // 👤 USUARIO EMPRESA
  if (empresaId) {
    return `/app/${empresaId}/dashboard`
  }

  return "/"
}

// ==================
// RUTAS
// ==================
const routes = [
  // ==================
  // LOGIN
  // ==================
  {
    path: "/",
    name: "Login",
    component: LoginAdmin,
    meta: { public: true }
  },

  // ==================
  // USUARIO EMPRESA
  // ==================
  {
    path: "/app/:empresaId/dashboard",
    name: "AppDashboard",
    component: DashboardView,
    meta: { requiresAuth: true }
  },
  {
    path: "/app/:empresaId/temperaturas",
    name: "AppTemperaturas",
    component: TemperaturasView,
    meta: { requiresAuth: true }
  },

  // ==================
  // ADMIN
  // ==================
  {
    path: "/admin",
    name: "AdminDashboard",
    component: AdminDashboard,
    meta: { requiresAuth: true, role: "admin" }
  },
  {
    path: "/admin/empresas",
    name: "AdminEmpresas",
    component: EmpresasView,
    meta: { requiresAuth: true, role: "admin" }
  },
  {
    path: "/admin/usuarios",
    name: "AdminUsuarios",
    component: UsuariosView,
    meta: { requiresAuth: true, role: "admin" }
  },
  {
    path: "/admin/temperaturas",
    name: "AdminTemperaturas",
    component: TemperaturasView,
    meta: { requiresAuth: true, role: "admin" }
  },

  // ==================
  // LEGACY
  // ==================
  {
    path: "/dashboard",
    redirect: () => {
      const user = JSON.parse(localStorage.getItem("user") || "null")
      return user?.empresa?.id
        ? `/app/${user.empresa.id}/dashboard`
        : "/"
    }
  },

  // ==================
  // CATCH ALL
  // ==================
  {
    path: "/:pathMatch(.*)*",
    redirect: "/"
  }
]

// ==================
// ROUTER
// ==================
const router = createRouter({
  history: createWebHistory(),
  routes
})

// ==================
// GUARD GLOBAL
// ==================
router.beforeEach((to, from, next) => {
  const rawUser = localStorage.getItem("user")
  const user = rawUser ? JSON.parse(rawUser) : null
  const roleKey = user?.role?.key
  const userEmpresaId = user?.empresa?.id

  // Público
  if (to.meta.public) {
    if (user) return next(getDefaultRouteByRole(user))
    return next()
  }

  // Requiere login
  if (to.meta.requiresAuth && !user) {
    return next("/")
  }

  // ❌ Admin no entra a rutas /app
  if (to.path.startsWith("/app") && roleKey === "admin") {
    return next("/admin")
  }

  // 🔐 Seguridad empresa
  if (to.params.empresaId) {
    const empresaId = Number(to.params.empresaId)
    if (empresaId !== userEmpresaId) {
      return next(getDefaultRouteByRole(user))
    }
  }

  // 🔐 Solo admin
  if (to.meta.role === "admin" && roleKey !== "admin") {
    return next(getDefaultRouteByRole(user))
  }

  next()
})

export default router
