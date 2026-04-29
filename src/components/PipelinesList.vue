<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router'; 
import Drag from './Drag.vue';
import PipelineCard from './PipelineCard.vue';

const router = useRouter(); 

// 1. CARGAMOS LOS CREADOS POR EL USUARIO (Caché local)
let localPipelines: any[] = [];
try {
  const savedData = localStorage.getItem('pipelines_user_db'); // Usamos una key nueva para evitar conflictos
  if (savedData) {
    localPipelines = JSON.parse(savedData);
  }
} catch (error) {
  localPipelines = []; 
}

// 2. Variable reactiva general
const pipelinesList = ref<any[]>(localPipelines);

// 3. Función para guardar SOLO los locales
const syncDatabase = () => {
  // Filtramos para NO guardar en caché los que vienen del backend
  const userPipes = pipelinesList.value.filter(p => !p.is_readonly);
  localStorage.setItem('pipelines_user_db', JSON.stringify(userPipes));
};

// 4. Traemos los pipelines del backend
const fetchPipelines = async () => {
  try {
    const response = await fetch('http://138.4.27.55:5667/pipelines/all'); 
    if (response.ok) {
      const data = await response.json();
      const backendPipes = Array.isArray(data) ? data : Object.values(data);
      
      // 1. Marcamos los del backend como readonly
      const protectedPipes = backendPipes.map(p => ({ ...p, is_readonly: true }));

      // 2. Cargamos los del usuario (local)
      let localPipes: any[] = [];
      const savedData = localStorage.getItem('pipelines_user_db');
      if (savedData) {
        localPipes = JSON.parse(savedData);
      }

      // 3. FILTRO DE SEGURIDAD: 
      // Eliminamos de la lista local cualquier pipeline que tenga el mismo ID que uno del backend
      // Esto evita que aparezcan duplicados si algo se guardó mal antes.
      const cleanLocalPipes = localPipes.filter(lp => 
        !protectedPipes.some(bp => bp.pipeline_id === lp.pipeline_id)
      );

      // 4. CONSTRUIMOS LA LISTA FINAL: Siempre primero los maestros, luego los de usuario
      pipelinesList.value = [...protectedPipes, ...cleanLocalPipes];
      
      // Actualizamos el storage local para que esté limpio de duplicados
      localStorage.setItem('pipelines_user_db', JSON.stringify(cleanLocalPipes));
    }
  } catch (error) {
    console.error("Error cargando pipelines:", error);
  }
};

onMounted(() => {
  fetchPipelines();
});

const showImportModal = ref(false);
const searchQuery = ref('');
const selectedPipelineId = ref<string | null>(null);
const showToast = ref(false);
const toastPipelineId = ref('');
const toastAction = ref('');

const filteredPipelines = computed(() => {
  if (!searchQuery.value) return pipelinesList.value;
  
  const query = searchQuery.value.toLowerCase();
  
  return pipelinesList.value.filter(pipeline => {
    // Soportamos tanto el id nuevo (pipeline_id) como el viejo (name)
    const id = pipeline.pipeline_id || pipeline.name || '';
    const desc = pipeline.pipeline_description || '';
    
    return id.toLowerCase().includes(query) || desc.toLowerCase().includes(query);
  });
});

// Computed para saber si el seleccionado es intocable
const isSelectedReadonly = computed(() => {
  if (!selectedPipelineId.value) return false;
  const pipe = pipelinesList.value.find(p => p.pipeline_id === selectedPipelineId.value);
  return pipe ? pipe.is_readonly : false;
});

// ... (Aquí siguen tus funciones toggleSelection, etc.)

const toggleSelection = (id: string) => {
  if (selectedPipelineId.value === id) {
    selectedPipelineId.value = null;
  } else {
    selectedPipelineId.value = id;
  }
};

// LÓGICA PARA DOBLE CLIC (Navegar al diseñador)
const handleDoubleClick = (id: string) => {
  // Nota: Si en tu router la ruta es distinta (ej. /design en lugar de /edit), cámbiala aquí
  router.push(`/detailed/pipelines/${id}/edit`);
};

const handleImportClick = () => {
  if (!selectedPipelineId.value) {
    showImportModal.value = true;
  }
};

const handleAddClick = () => {
  if (!selectedPipelineId.value) {
    router.push('/detailed/pipelines/add'); 
  }
};

const handleEditClick = () => {
  if (selectedPipelineId.value) {
    router.push(`/detailed/pipelines/${selectedPipelineId.value}/edit`);
  }
};

const handleExport = () => {
  if (!selectedPipelineId.value) return;

  // 1. Buscamos toda la información de la tarjeta seleccionada
  const pipelineToExport = pipelinesList.value.find(p => p.pipeline_id === selectedPipelineId.value);
  if (!pipelineToExport) return;

  // 2. Creamos el archivo JSON en la memoria del navegador
  const blob = new Blob([JSON.stringify(pipelineToExport, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  
  // 3. Forzamos la descarga nativa
  const a = document.createElement('a');
  a.href = url;
  a.download = `${pipelineToExport.pipeline_id}.json`; // Ej: PIPE-SN-001.json
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
};

// LÓGICA PARA DUPLICAR
const handleDuplicate = () => {
  if (!selectedPipelineId.value) return;

  const originalPipeline = pipelinesList.value.find(p => p.pipeline_id === selectedPipelineId.value);
  if (!originalPipeline) return;

  const baseIdMatch = originalPipeline.pipeline_id.match(/^(.*?)(?: \(\d+\))?$/);
  const baseId = baseIdMatch ? baseIdMatch[1] : originalPipeline.pipeline_id;

  let counter = 1;
  let newId = `${baseId} (${counter})`;
  while (pipelinesList.value.some(p => p.pipeline_id === newId)) {
    counter++;
    newId = `${baseId} (${counter})`;
  }

  const newPipeline = JSON.parse(JSON.stringify(originalPipeline));
  newPipeline.pipeline_id = newId;

  pipelinesList.value.push(newPipeline);
  syncDatabase(); // Guardamos en local

  // Activamos el Pop-Up dinámico para Duplicar
  toastPipelineId.value = originalPipeline.pipeline_id;
  toastAction.value = 'duplicated';
  showToast.value = true;

  setTimeout(() => { showToast.value = false; }, 3500);
};

// LÓGICA PARA ELIMINAR
const handleDelete = () => {
  if (!selectedPipelineId.value || isSelectedReadonly.value) return;

  const isConfirmed = confirm(`Are you sure you want to delete ${selectedPipelineId.value}?`);
  if (!isConfirmed) return;

  const idToDelete = selectedPipelineId.value;
  pipelinesList.value = pipelinesList.value.filter(p => p.pipeline_id !== idToDelete);
  syncDatabase(); // Guardamos en local
  selectedPipelineId.value = null;

  // Activamos el Pop-Up dinámico para Eliminar
  toastPipelineId.value = idToDelete;
  toastAction.value = 'deleted';
  showToast.value = true;

  setTimeout(() => { showToast.value = false; }, 3500);
};

const handleOverview = () => {
  router.push('/execution/simulations');
};

// LÓGICA PARA IMPORTAR
const handleImportSuccess = () => {
  // 1. Cerramos el modal
  showImportModal.value = false;
  
  // 2. Recargamos la lista desde el LocalStorage
  const savedData = localStorage.getItem('pipelines_db');
  if (savedData) {
    pipelinesList.value = JSON.parse(savedData);
  }

  // 3. Mostramos el Toast dinámico de éxito
  toastPipelineId.value = 'File';
  toastAction.value = 'imported successfully';
  showToast.value = true;

  setTimeout(() => { showToast.value = false; }, 3500);
};
</script>

<template>
  <div class="view-container">
    <nav class="breadcrumbs">
      <span class="clickable">Simulation Environment</span> &gt; 
      <span class="clickable">Overview Archive</span> &gt; 
      <span class="clickable">Problem Definition</span> &gt; 
      <span class="clickable">Mission Characterization</span> &gt; 
      <span class="active">Pipelines Design</span>
    </nav>

    <div class="top-nav">
      <button class="btn-back" @click="$router.back()">&lt; Back</button>
      <button class="btn-primary" @click="handleOverview">Overview</button>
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
          <span class="search-icon"><img src="/Search.svg"></span>
        </div>
        
        <div class="action-buttons">
          <!-- <button 
            class="btn-action" 
           :class="{ disabled: !selectedPipelineId }"
           @click="handleEditClick"
          >
            <img src="/actions/Edit.svg">Edit
          </button> -->
          
          <button 
            class="btn-action" 
            :class="{ disabled: !selectedPipelineId || isSelectedReadonly }"
            @click="handleDelete"
            :title="isSelectedReadonly ? 'Cannot delete core pipelines' : ''"
           >
            <img src="/actions/Delete.svg">Delete
          </button>
          
          <!-- <button 
            class="btn-action" 
            :class="{ disabled: !selectedPipelineId }"
            @click="handleDuplicate"
          >
            <img src="/actions/Duplicate.svg">Duplicate
          </button> -->
          
          <button 
            class="btn-action" 
            :class="{ disabled: !selectedPipelineId }"
            @click="handleExport"
          >
          <img src="/actions/Export.svg">Export
          </button>
          
          <button 
            class="btn-action" 
            :class="{ 'disabled': selectedPipelineId, 'text-teal': !selectedPipelineId }" 
            @click="handleImportClick"
          >
            <img src="/actions/Import.svg">Import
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
        @dblclick="handleDoubleClick(pipeline.pipeline_id)"
      />
    </div>

    <div v-if="filteredPipelines.length === 0" class="no-results">
      <p>No pipelines found</p>
    </div>

    <Teleport to="body">
      <Drag 
        v-if="showImportModal" 
        @close="showImportModal = false" 
        @imported="handleImportSuccess" 
      />
    </Teleport>

    <Teleport to="body">
      <transition name="toast-slide">
        <div v-if="showToast" class="success-toast">
          <div class="toast-icon">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#65A30D" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
              <polyline points="22 4 12 14.01 9 11.01"></polyline>
            </svg>
          </div>
          <div class="toast-content">
            <h4>Success</h4>
            <p><strong>{{ toastPipelineId }}</strong> {{ toastAction }}</p>
          </div>
          <button class="toast-close" @click="showToast = false">✕</button>
        </div>
      </transition>
    </Teleport>

  </div>
</template>

<style scoped src="./PipelinesList.css"></style>