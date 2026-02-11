<template>
  <div class="flex items-center justify-center min-h-screen bg-neutral-900 p-4"
    style="background-image: url('https://img.freepik.com/foto-gratuito/colorato-nebulosa-di-sfondo_1048-1944.jpg')">
    <div class="bg-neutral-800 shadow-lg rounded-2xl p-8 w-full max-w-md flex flex-col items-center">

      <!-- Logo -->
      <img src="https://www.gpsenchile.com/wp-content/uploads/2023/06/logowebblanco.png" alt="Logo"
        class="w-32 sm:w-40 mb-6" />

      <h2 class="text-3xl font-semibold text-center mb-8 text-neutral-100">
        Bienvenido
      </h2>

      <!-- FORM LOGIN -->
      <form @submit.prevent="login" class="w-full space-y-6">

        <!-- Usuario -->
        <div>
          <label class="block text-sm text-neutral-300 mb-2">Usuario</label>
          <input v-model="username" type="text" placeholder="Usuario" class="w-full border border-neutral-600 bg-neutral-700 rounded-md px-4 py-3
                   text-neutral-100 focus:ring-2 focus:ring-teal-500 focus:outline-none" required />
        </div>

        <!-- Contraseña -->
        <div class="flex flex-col w-full relative">
          <div class="flex justify-between items-center mb-2">
            <label class="text-sm text-neutral-300">Contraseña</label>
            <a href="#" @click.prevent="showForgot = true" class="text-teal-600 hover:text-teal-500 text-sm">
              ¿Olvidaste tu contraseña?
            </a>
          </div>

          <div class="relative">
            <input v-model="password" :type="showPassword ? 'text' : 'password'" placeholder="••••••••••••" class="w-full border border-neutral-600 bg-neutral-700 rounded-md px-4 pr-10 py-3
                     text-neutral-100 focus:ring-2 focus:ring-teal-500 focus:outline-none" required />
            <button type="button" @click="showPassword = !showPassword"
              class="absolute inset-y-0 right-3 flex items-center text-neutral-400">
              <SvgIcon :name="showPassword ? 'eye' : 'eye-off'" />
            </button>
          </div>
        </div>

        <!-- Botón -->
        <button type="submit" class="w-full bg-teal-600 hover:bg-teal-500
                 text-white font-medium py-3 rounded-md transition-all text-lg">
          Ingresar
        </button>

        <!-- Error -->
        <p v-if="error" class="text-red-500 text-center text-sm mt-2">
          {{ error }}
        </p>

        <!-- Contacto -->
        <div class="flex justify-center items-center gap-2 text-sm mt-2">
          <span class="text-neutral-100">Contáctanos:</span>
          <a href="#" @click.prevent="showContact = true" class="text-teal-600 hover:text-teal-500">
            informatica@sinergygroup.cl
          </a>
        </div>
      </form>

      <!-- MODAL CONTACTO -->
      <div v-if="showContact" class="fixed inset-0 bg-black/50 flex justify-center items-center z-50"
        @click.self="showContact = false">
        <div class="bg-neutral-800 p-6 rounded-lg w-full max-w-md relative space-y-6">
          <button @click="showContact = false"
            class="absolute top-2 right-2 text-neutral-300 hover:text-red-500 font-bold text-2xl">
            &times;
          </button>

          <h2 class="text-2xl font-semibold text-neutral-100 text-center">
            Contáctanos
          </h2>

          <form @submit.prevent="handleContact" class="space-y-4">
            <input v-model="nombre" placeholder="Nombre" class="w-full border border-neutral-600 bg-neutral-700
                     text-neutral-100 rounded px-3 py-2 focus:outline-none" required />

            <input v-model="email" type="email" placeholder="Email" class="w-full border border-neutral-600 bg-neutral-700
                     text-neutral-100 rounded px-3 py-2 focus:outline-none" required />

            <textarea v-model="mensaje" rows="4" placeholder="Mensaje" class="w-full border border-neutral-600 bg-neutral-700
                     text-neutral-100 rounded px-3 py-2 focus:outline-none" required />

            <button type="submit" class="w-full bg-teal-600 hover:bg-teal-500 text-white py-2 rounded">
              Enviar
            </button>
          </form>
        </div>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, nextTick } from "vue"
import { useRouter } from "vue-router"
import SvgIcon from "@/components/icons/SvgIcon.vue"
import { login as loginApi } from "@/services/authService"
import { authStore } from "@/stores/authStore"

const router = useRouter()

const username = ref("")
const password = ref("")
const showPassword = ref(false)
const error = ref("")

const showForgot = ref(false)
const showContact = ref(false)
const nombre = ref("")
const email = ref("")
const mensaje = ref("")

// ✅ RUTA ÚNICA Y CORRECTA
const getDefaultRoute = (user) => {
  const empresaId = user?.empresa?.id
  if (!empresaId) return "/"
  return `/app/${empresaId}/dashboard`
}

const login = async () => {
  error.value = ""

  try {
    const response = await loginApi(username.value, password.value)

    // 🔑 NORMALIZACIÓN CLAVE
    const user = {
      ...response.user,
      empresa: response.user.empresa ?? {
        id: response.user.empresa_id
      },
      permissions: response.permissions || []
    }

    authStore.setUser(user)

    await nextTick()

    router.replace(getDefaultRoute(user))

  } catch (err) {
    console.error(err)
    error.value = "Usuario o contraseña incorrectos"
  }
}

const handleContact = () => {
  nombre.value = ""
  email.value = ""
  mensaje.value = ""
  showContact.value = false
}
</script>
