<script setup lang="ts">
import { ref } from 'vue';
import Header from './components/Header.vue';
import Drag from './components/Drag.vue'; // Actualizado nombre del componente

// Estado para controlar la visibilidad del modal
const showImportModal = ref(false);
</script>

<template>
  <div class="app-layout">
    <Header />
    
    <main class="main-content">
      <div class="actions-bar">
         <h2>Pipelines</h2>
         <button @click="showImportModal = true" class="btn-import">
           + Import Pipeline
         </button>
      </div>
      
      <div class="content-placeholder">
        <p>Contenido del Dashboard...</p>
      </div>
    </main>

    <Teleport to="body">
      <Drag 
        v-if="showImportModal" 
        @close="showImportModal = false" 
      />
    </Teleport>
  </div>
</template>

<style scoped>
.app-layout {
  min-height: 100vh;
  background-color: #f4f6f8;
  font-family: 'Roboto', sans-serif;
}

.main-content {
  padding: 24px;
  max-width: 1200px;
  margin: 0 auto;
}

.actions-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.actions-bar h2 {
  font-size: 20px;
  color: #181A1C;
  font-weight: 600;
  margin: 0;
}

/* --- NUEVO ESTILO DEL BOTÓN (Igual que Figma) --- */
.btn-import {
  display: flex;
  padding: 8px 16px; /* Un pelín más ancho que el del modal para destacar */
  justify-content: center;
  align-items: center;
  gap: 8px;

  background-color: #0F92A3; /* Mismo Teal que el modal */
  border: 1px solid #0F92A3;
  border-radius: 6px; /* Mismo radio */
  
  color: white;
  font-family: 'Roboto', sans-serif;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: background-color 0.2s;
}

.btn-import:hover {
  background-color: #0d7a8a; /* Efecto hover consistente */
  border-color: #0d7a8a;
}

.content-placeholder {
  border: 1px dashed #ccc;
  padding: 40px;
  text-align: center;
  color: #999;
  background: white;
  border-radius: 8px;
}
</style>