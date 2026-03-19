<script setup lang="ts">
import { useRoute, useRouter } from 'vue-router';

const route = useRoute();
const router = useRouter();

// Sacamos el ID de la simulación de la URL (ej: SIM-CD-001)
const simulationId = route.params.id;

const goBack = () => {
  router.push('/execution/simulations');
};
</script>

<template>
  <div class="detailed-executor-view">
    <nav class="breadcrumbs">
      <span>Simulation Environment</span> &gt; 
      <span class="clickable" @click="goBack">Simulations Overview</span> &gt; 
      <span class="active">{{ simulationId }}</span>
    </nav>

    <div class="top-nav">
      <button class="btn-back" @click="goBack">&lt; Back to Overview</button>
      <button class="btn-primary" @click="$router.push('/')">Design</button>
    </div>

    <div class="content-placeholder">
      <h2>Simulation Details: <span class="text-teal">{{ simulationId }}</span></h2>
      <p>Detailed execution metrics, node statuses, and logs will go here.</p>
    </div>
  </div>
</template>

<style scoped>
.detailed-executor-view {
  display: flex;
  flex-direction: column;
  gap: 16px;
  height: 100%;
}

.breadcrumbs { font-size: 12px; color: #0F92A3; }
.breadcrumbs .clickable { cursor: pointer; }
.breadcrumbs .clickable:hover { text-decoration: underline; }
.breadcrumbs .active { color: #334155; }

.top-nav { display: flex; justify-content: space-between; align-items: center; }
.btn-back { background: none; border: none; color: #0F92A3; font-weight: 500; cursor: pointer; padding: 0; }

/* Botón Design */
.btn-primary {
  background-color: #0F92A3;
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 4px;
  font-weight: 500;
  font-size: 13px;
  cursor: pointer;
}
.btn-primary:hover {
  background-color: #0d7a8a;
}

.content-placeholder {
  background: white;
  border: 1px dashed #CBD5E1;
  border-radius: 8px;
  padding: 40px;
  text-align: center;
  color: #64748B;
  flex-grow: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.content-placeholder h2 {
  color: #1E293B;
  margin-bottom: 8px;
}
.text-teal { color: #0F92A3; }
</style>