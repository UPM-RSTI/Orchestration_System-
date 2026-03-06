<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import styles from './Header.module.css'

const currentDate = ref(new Date())

let timer: ReturnType<typeof setInterval> | undefined

onMounted(() => {
  timer = setInterval(() => {
    currentDate.value = new Date()
  }, 1000)
})

onUnmounted(() => {
  if (timer) clearInterval(timer)
})

const timeString = computed(() =>
  currentDate.value.toLocaleTimeString('es-ES', {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: false,
    timeZone: 'UTC'
  })
)

const dateString = computed(() =>
  currentDate.value
    .toLocaleDateString('es-ES', {
      day: 'numeric',
      month: 'short',
      year: 'numeric',
      timeZone: 'UTC'
    })
    .toLowerCase()
)

// Handlers (evita "is not defined" en el template) [web:51]
function onClockClick() {
  // TODO: acción
}
function onWrenchClick() {
  // TODO: acción
}
function onSettingsClick() {
  // TODO: acción
}
</script>

<template>
  <div :class="styles.header">
    <img src="/Logo.svg" :class="styles.headerLogoIcon" alt="Logo" />

    <div :class="styles.headerClockelement">
      <img src="/Clock.svg" :class="styles.timeClockIcon" alt="Clock" />
      <div :class="styles.textContent">
        <div :class="styles.utc">{{ timeString }} UTC</div>
        <div :class="styles.monthDayYear">{{ dateString }}</div>
      </div>
    </div>

    <div :class="styles.headerRightpanel">
      <!-- Iconos como botones -->
      <div :class="styles.textContent">
        <button
          type="button"
          :class="styles.iconButton"
          aria-label="Reloj"
          @click="onClockClick"
        >
          <img src="/Clock.svg" :class="styles.timeClockIcon" alt="" />
        </button>

        <button
          type="button"
          :class="styles.iconButton"
          aria-label="Herramientas"
          @click="onWrenchClick"
        >
          <img src="/Wrench.svg" :class="styles.timeClockIcon" alt="" />
        </button>

        <button
          type="button"
          :class="styles.iconButton"
          aria-label="Ajustes"
          @click="onSettingsClick"
        >
          <img src="/Settings.svg" :class="styles.timeClockIcon" alt="" />
        </button>
      </div>

      <div :class="styles.menubarItem">
        <div :class="styles.avatar">
          <img src="/User.svg" :class="styles.userUserIcon" alt="User" />
        </div>
        <div :class="styles.menuItem">Admin</div>
        
        <button
          type="button"
          :class="styles.iconButton"
          aria-label="Herramientas"
          @click="onWrenchClick"
        >
          <img src="/Down [B].svg" :class="styles.arrowsSingleDownB" alt="Down [B]" />
        </button>
      </div>
    </div>
  </div>
</template>
