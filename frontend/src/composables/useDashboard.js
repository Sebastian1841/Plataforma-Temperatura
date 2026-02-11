import { ref, onMounted } from "vue"
import { getDashboardKpis } from "@/services/dashboard.service"

export function useDashboard() {
    const kpis = ref({
        total: 0,
        ok: 0,
        proxima: 0,
        vencida: 0
    })

    const loading = ref(true)

    async function loadKpis() {
        loading.value = true
        const data = await getDashboardKpis()
        kpis.value = data
        loading.value = false
    }

    onMounted(loadKpis)

    return { kpis, loading }
}
