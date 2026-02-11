<template>
  <div class="loader" :style="{ '--accent': color }">
    <div class="truckWrapper">

      <!-- CUERPO DEL CAMIÓN -->
      <div class="truckBody">
        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 240 93">
          <!-- CAJA / CARGA -->
          <rect
            x="6.5"
            y="1.5"
            width="165"
            height="90"
            rx="3"
            fill="#DFDFDF"
            stroke="#282828"
            stroke-width="3"
          />

          <!-- 🔢 NÚMERO CENTRADO Y MÁS GRANDE -->
          <text
            x="95"
            y="58"
            font-size="36"
            font-weight="800"
            text-anchor="middle"
            fill="#1f2937"
          >
            {{ value }}
          </text>

          <!-- CABINA -->
          <path
            stroke-width="3"
            stroke="#282828"
            :fill="color"
            d="M178 22.5H224C225.2 22.5 226.2 23.2 226.6 24.2L238 56.8C238.2 57.2 238.3 57.5 238.3 57.9V89C238.3 90.4 237.2 91.5 235.8 91.5H178C176.6 91.5 175.5 90.4 175.5 89V25C175.5 23.6 176.6 22.5 178 22.5Z"
          />

          <!-- VENTANA -->
          <path
            stroke-width="3"
            stroke="#282828"
            fill="#7D7C7C"
            d="M190 33.5H223C224 33.5 225 34.1 225.3 35.1L231 52.1C231.5 53.7 230.3 55.5 228.6 55.5H190C188.6 55.5 187.5 54.4 187.5 53V36C187.5 34.6 188.6 33.5 190 33.5Z"
          />

          <!-- LUZ -->
          <rect
            x="233"
            y="63"
            width="5"
            height="7"
            rx="1"
            fill="#FFFCAB"
            stroke="#282828"
            stroke-width="2"
          />

          <!-- PARACHOQUE -->
          <rect
            x="1"
            y="84"
            width="6"
            height="4"
            rx="2"
            fill="#DFDFDF"
            stroke="#282828"
            stroke-width="2"
          />
        </svg>
      </div>

      <!-- RUEDAS -->
      <div class="truckTires">
        <svg viewBox="0 0 30 30">
          <circle r="13.5" cx="15" cy="15" fill="#282828" />
          <circle r="7" cx="15" cy="15" fill="#DFDFDF" />
        </svg>
        <svg viewBox="0 0 30 30">
          <circle r="13.5" cx="15" cy="15" fill="#282828" />
          <circle r="7" cx="15" cy="15" fill="#DFDFDF" />
        </svg>
      </div>

      <!-- CARRETERA -->
      <div class="road"></div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  color: {
    type: String,
    default: "#16a34a"
  },
  value: {
    type: [Number, String],
    default: 0
  }
})
</script>

<style>
/* NO scoped */

.loader {
  display: flex;
  justify-content: center;
  padding: 6px 0;
  transform: scale(0.9);
}

/* CONTENEDOR */
.truckWrapper {
  width: 260px;
  height: 120px;
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-end;
  overflow-y: hidden;
  overflow-x: visible;
}

/* CUERPO */
.truckBody {
  width: 230px;
  margin-bottom: 10px;
  animation: motion 1s linear infinite;
}

@keyframes motion {
  0% { transform: translateY(0); }
  50% { transform: translateY(3px); }
  100% { transform: translateY(0); }
}

/* RUEDAS */
.truckTires {
  position: absolute;
  bottom: 2px;
  left: 40px;
  width: 160px;
  display: flex;
  justify-content: space-between;
}

.truckTires svg {
  width: 35px;
  height: 35px;
}

/* CARRETERA */
.road {
  width: 100%;
  height: 2px;
  background-color: var(--accent);
  border-radius: 3px;
  position: relative;
}

.road::before,
.road::after {
  content: "";
  position: absolute;
  height: 100%;
  background-color: var(--accent);
  border-left: 6px solid white;
  animation: roadAnimation 1.4s linear infinite;
}

.road::before {
  width: 24px;
  right: -50%;
}

.road::after {
  width: 12px;
  right: -65%;
}

@keyframes roadAnimation {
  0% { transform: translateX(0); }
  100% { transform: translateX(-350px); }
}
</style>