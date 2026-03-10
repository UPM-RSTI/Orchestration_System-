<script setup lang="ts">
import { ref, computed } from 'vue';
import { useRouter } from 'vue-router'; // <-- Importamos el router
import Drag from './Drag.vue';
import PipelineCard from './PipelineCard.vue';
import pipelinesData from '../assets/pipelines.json'; // Ojo a la ruta del JSON

const router = useRouter(); // Inicializamos el router

const showImportModal = ref(false);
const searchQuery = ref('');
const selectedPipelineId = ref<string | null>(null);

const filteredPipelines = computed(() => {
  if (!searchQuery.value) return pipelinesData;
  const query = searchQuery.value.toLowerCase();
  return pipelinesData.filter(pipeline => 
    pipeline.pipeline_id.toLowerCase().includes(query) ||
    pipeline.pipeline_description?.toLowerCase().includes(query)
  );
});

const toggleSelection = (id: string) => {
  if (selectedPipelineId.value === id) {
    selectedPipelineId.value = null;
  } else {
    selectedPipelineId.value = id;
  }
};

const handleImportClick = () => {
  if (!selectedPipelineId.value) {
    showImportModal.value = true;
  }
};

const handleAddClick = () => {
  if (!selectedPipelineId.value) {
    router.push('/add'); // <-- Navegamos con Vue Router
  }
};
</script>

<template>
  <div class="view-container">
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
          <input type="text" placeholder="Search..." v-model="searchQuery" />
          <span class="search-icon"><img src="/public/Search.svg"></span>
        </div>
        
        <div class="action-buttons">
          <button class="btn-action" :class="{ disabled: !selectedPipelineId }">
            <img src="/public/actions/Edit.svg">Edit
          </button>
          <button class="btn-action" :class="{ disabled: !selectedPipelineId }">
            <img src="/public/actions/Delete.svg">Delete
          </button>
          <button class="btn-action" :class="{ disabled: !selectedPipelineId }">
            <img src="/public/actions/Duplicate.svg">Duplicate
          </button>
          <button class="btn-action" :class="{ disabled: !selectedPipelineId }">
            <img src="/public/actions/Export.svg">Export
          </button>
          
          <button 
            class="btn-action" 
            :class="{ 'disabled': selectedPipelineId, 'text-teal': !selectedPipelineId }" 
            @click="handleImportClick"
          >
            <img src="/public/actions/Import.svg">Import
          </button>

          <button 
            :class="selectedPipelineId ? 'btn-action disabled' : 'btn-outline-teal'"
            @click="handleAddClick"
          >
            + Add
          </button>
        </div>
      </div>
    </div>

    <div class="pipelines-grid">
      <PipelineCard 
        v-for="pipeline in filteredPipelines" 
        :key="pipeline.pipeline_id" 
        :pipeline="pipeline" 
        :is-selected="selectedPipelineId === pipeline.pipeline_id"
        @seleccionar="toggleSelection(pipeline.pipeline_id)"
      />
    </div>

    <div v-if="filteredPipelines.length === 0" class="no-results">
      <p>No pipelines found matching "{{ searchQuery }}"</p>
    </div>

    <Teleport to="body">
      <Drag 
        v-if="showImportModal" 
        @close="showImportModal = false" 
      />
    </Teleport>
  </div>
</template>

<style scoped src="./PipelinesList.css"></style>