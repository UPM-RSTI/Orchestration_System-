<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'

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

// Handlers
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
  <div class="header">
    <img src="/Logo.svg" class="headerLogoIcon" alt="Logo" />

    <div class="headerClockelement">
      <img src="/Clock.svg" class="timeClockIcon" alt="Clock" />
      <div class="textContent">
        <div class="utc">{{ timeString }} UTC</div>
        <div class="monthDayYear">{{ dateString }}</div>
      </div>
    </div>

    <div class="headerRightpanel">
      <div class="textContent">
        <button
          type="button"
          class="iconButton"
          aria-label="Reloj"
          @click="onClockClick"
        >
          <img src="/Clock.svg" class="timeClockIcon" alt="" />
        </button>

        <button
          type="button"
          class="iconButton"
          aria-label="Herramientas"
          @click="onWrenchClick"
        >
          <img src="/Wrench.svg" class="timeClockIcon" alt="" />
        </button>

        <button
          type="button"
          class="iconButton"
          aria-label="Ajustes"
          @click="onSettingsClick"
        >
          <img src="/Settings.svg" class="timeClockIcon" alt="" />
        </button>
      </div>

      <div class="menubarItem">
        <div class="avatar">
          <img src="/User.svg" class="userUserIcon" alt="User" />
        </div>
        <div class="menuItem">Admin</div>
        
        <button
          type="button"
          class="iconButton"
          aria-label="Herramientas"
          @click="onWrenchClick"
        >
          <img src="/Down [B].svg" class="arrowsSingleDownB" alt="Down [B]" />
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped src="./Header.css"></style>
