<script setup lang="ts">
import { useRouter } from 'vue-router';

const router = useRouter();

const goBack = () => {
  router.push('/');
};
</script>

<template>
    <div class="add-pipeline-view">
    <nav class="breadcrumbs">
      <span>Simulation Environment</span> &gt; 
      <span>Overview Archive</span> &gt; 
      <span>Problem Definition</span> &gt; 
      <span>Mission Characterization</span> &gt; 
      <span @click="goBack" class="clickable-crumb">Pipelines Design</span> &gt;
      <span class="active">Add Pipeline</span>
    </nav>

    <div class="top-nav">
      <button class="btn-back" @click="goBack">&lt; Back</button>
      <button class="btn-primary">Overview</button>
    </div>
    </div>
</template>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  background-color: rgba(15, 23, 42, 0.4); /* Fondo oscuro semitransparente */
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000; /* Para asegurarnos de que quede por encima de todo */
}

.modal-content {
  background: #FFFFFF;
  padding: 32px;
  border-radius: 8px;
  min-width: 400px;
  text-align: center;
  box-shadow: 0px 10px 15px -3px rgba(0, 0, 0, 0.1);
  font-family: 'Roboto', sans-serif;
}

h2 {
  color: #1E293B;
  margin-top: 0;
  font-size: 20px;
}

p {
  color: #64748B;
  margin-bottom: 24px;
  font-size: 14px;
}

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
</style>