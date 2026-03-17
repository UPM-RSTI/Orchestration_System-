<script setup lang="ts">
import { useRouter } from 'vue-router';

const router = useRouter();

// Función temporal para poder volver a la lista mientras construyes esto
const goBack = () => {
  router.push('/');
};
</script>

<template>
  <div class="simulations-view">
    <nav class="breadcrumbs">
      <span>Simulation Environment</span> &gt; 
      <span class="active">Simulations Overview</span>
    </nav>

    <div class="top-nav">
      <button class="btn-back" @click="goBack">&lt; Back to Pipelines</button>
    </div>

    <div class="content-placeholder">
      <h2>Simulations Overview</h2>
      <p>This view is under construction. Executor implementation goes here.</p>
    </div>
  </div>
</template>

<style scoped>
.simulations-view {
  display: flex;
  flex-direction: column;
  gap: 16px;
  height: 100%;
}

.breadcrumbs { font-size: 12px; color: #0F92A3; }
.breadcrumbs .active { color: #334155; }

.top-nav { display: flex; justify-content: space-between; align-items: center; }
.btn-back { background: none; border: none; color: #0F92A3; font-weight: 500; cursor: pointer; padding: 0; }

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
</style>