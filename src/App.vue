<script setup lang="ts">
import { ref } from 'vue';
import Header from './components/Header.vue';
import Sidebar from './components/Sidebar.vue';
import Drag from './components/Drag.vue';
import PipelineCard from './components/PipelineCard.vue';

// Importamos el JSON directamente (Ajusta la ruta si no lo guardaste en assets)
import pipelinesData from './assets/pipelines.json';

const showImportModal = ref(false);
</script>

<template>
  <div class="app-layout">
    <Sidebar />
    
    <div class="main-wrapper">
      <Header />
      
      <main class="main-content">
        <nav class="breadcrumbs">
          <span>Simulation Environment</span> &gt; 
          <span>Overview Archive</span> &gt; 
          <span>Problem Definition</span> &gt; 
          <span>Mission Characterization</span> &gt; 
          <span class="active">Pipelines Design</span>
        </nav>

        <div class="top-nav">
          <button class="btn-back">&lt; Back</button>
          <button class="btn-primary">Overview</button>
        </div>

        <div class="stepper-container">
          <div class="step completed">
            <div class="circle">1</div>
            <span class="step-label">Problems</span>
          </div>
          <div class="step-line"></div>
          
          <div class="step completed">
            <div class="circle">2</div>
            <span class="step-label">Mission Characterization</span>
          </div>
          <div class="step-line"></div>
          
          <div class="step active">
            <div class="circle">3</div>
            <span class="step-label">Pipelines Design</span>
          </div>
        </div>

        <div class="toolbar-section">
          <p class="description-text"></p>
          
          <div class="toolbar-actions">
            <div class="search-input">
              <input type="text" placeholder="Search..." />
              <span class="search-icon"><img src="/public/Search.svg"></span>
            </div>
            
            <div class="action-buttons">
              <button class="btn-action disabled"><img src="/public/actions/Edit.svg">Edit</button>
              <button class="btn-action disabled"><img src="/public/actions/Delete.svg">Delete</button>
              <button class="btn-action disabled"><img src="/public/actions/Duplicate.svg">Duplicate</button>
              <button class="btn-action disabled"><img src="/public/actions/Export.svg">Export</button>
              <button class="btn-action text-teal" @click="showImportModal = true"><img src="/public/actions/Import.svg">Import</button>
              <button class="btn-outline-teal">+ Add</button>
            </div>
          </div>
        </div>

        <div class="pipelines-grid">
          <PipelineCard 
            v-for="pipeline in pipelinesData" 
            :key="pipeline.pipeline_id" 
            :pipeline="pipeline" 
          />
        </div>

        <div class="bottom-actions">
          <button class="btn-primary">Next</button>
        </div>
      </main>
    </div>

    <Teleport to="body">
      <Drag 
        v-if="showImportModal" 
        @close="showImportModal = false" 
      />
    </Teleport>
  </div>
</template>

<style scoped>
/* Layout Base */
.app-layout {
  display: flex;
  min-height: 100vh;
  background-color: #F8FAFB; 
  font-family: 'Roboto', sans-serif;
}

.main-wrapper {
  display: flex;
  flex-direction: column;
  flex: 1; 
  overflow-x: hidden;
}

.main-content {
  padding: 16px 32px;
  display: flex;
  flex-direction: column;
  gap: 20px; 
}

/* Breadcrumbs */
.breadcrumbs {
  font-size: 12px;
  color: #0F92A3;
  margin-bottom: 8px;
}
.breadcrumbs span:not(.active) {
  cursor: pointer;
}
.breadcrumbs .active {
  color: #334155;
}

/* Nav Superior */
.top-nav {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.btn-back {
  background: none;
  border: none;
  color: #0F92A3;
  font-weight: 500;
  cursor: pointer;
  padding: 0;
  font-size: 14px;
}

/* Stepper */
.stepper-container {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  margin: 10px 0 20px 0;
}

.step {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #0F92A3; 
  font-weight: 500;
}

.step-line {
  flex-grow: 1;
  height: 1px;
  background-color: #CBD5E1;
  margin: 0 16px;
}

.circle {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background-color: #0F92A3;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
}

/* Toolbar (Texto y Acciones) */
.toolbar-section {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  gap: 24px;
}

.description-text {
  font-size: 13px;
  color: #334155;
  margin: 0;
  max-width: 60%;
  line-height: 1.5;
}

.toolbar-actions {
  display: flex;
  align-items: center;
  gap: 16px;
}

.search-input {
  position: relative;
  display: flex;
  align-items: center;
}

.search-input input {
  padding: 6px 30px 6px 12px;
  border: 1px solid #CBD5E1;
  border-radius: 4px;
  font-size: 13px;
  width: 200px;
}

.search-icon {
  position: absolute;
  right: 8px;
  font-size: 12px;
  color: #94A3B8;
  display: flex;
  align-items: center;
}

.action-buttons {
  display: flex;
  align-items: center;
  gap: 12px;
}

.btn-action {
  background: none;
  border: none;
  font-size: 13px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 4px;
}

.btn-action.disabled {
  color: #CBD5E1;
  cursor: not-allowed;
}

.text-teal {
  color: #0F92A3;
  font-weight: 500;
}

/* Botones Principales */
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

.btn-outline-teal {
  background: white;
  color: #0F92A3;
  border: 1px solid #0F92A3;
  padding: 6px 12px;
  border-radius: 4px;
  font-weight: 500;
  font-size: 13px;
  cursor: pointer;
}

/* Contenedor de las Tarjetas Modificado a Grid */
.pipelines-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr); /* Crea 3 columnas de igual ancho */
  gap: 24px; /* Espacio entre las tarjetas */
  width: 100%;
  flex-grow: 1; 
  min-height: 300px;
}

/* Acciones Inferiores */
.bottom-actions {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}
</style>