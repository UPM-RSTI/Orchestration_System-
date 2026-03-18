<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();
const simulationsList = ref<any[]>([]);
const searchQuery = ref('');
const selectedSimulationId = ref<string | null>(null);

const showToast = ref(false);
const toastSimulationId = ref('');
const toastAction = ref('');

onMounted(() => {
  loadSimulations();
});

const loadSimulations = () => {
  const savedSims = localStorage.getItem('simulations_db');
  if (savedSims) {
    try {
      simulationsList.value = JSON.parse(savedSims).sort((a: any, b: any) => {
        return new Date(b.metadata.created_at).getTime() - new Date(a.metadata.created_at).getTime();
      });
    } catch (e) {
      console.error("Error parsing simulations", e);
    }
  }
};

const syncDatabase = () => {
  localStorage.setItem('simulations_db', JSON.stringify(simulationsList.value));
};

const formatDate = (dateString: string) => {
  const options: Intl.DateTimeFormatOptions = { 
    year: 'numeric', month: 'short', day: 'numeric', 
    hour: '2-digit', minute: '2-digit', second: '2-digit' 
  };
  return new Date(dateString).toLocaleDateString('en-US', options);
};

// --- LÓGICA DE FILTRADO Y SELECCIÓN ---
const filteredSimulations = computed(() => {
  if (!searchQuery.value) return simulationsList.value;
  const query = searchQuery.value.toLowerCase();
  return simulationsList.value.filter(sim => 
    sim.simulation_id.toLowerCase().includes(query) ||
    sim.pipeline_id.toLowerCase().includes(query)
  );
});

const toggleSelection = (id: string) => {
  if (selectedSimulationId.value === id) {
    selectedSimulationId.value = null;
  } else {
    selectedSimulationId.value = id;
  }
};

// --- LÓGICA DE BOTONES Y ESTADOS ---
const selectedSim = computed(() => 
  simulationsList.value.find(s => s.simulation_id === selectedSimulationId.value)
);

const canPlay = computed(() => selectedSim.value?.status === 'Paused');
const canPause = computed(() => selectedSim.value?.status === 'Running');
const canStop = computed(() => ['Running', 'Paused'].includes(selectedSim.value?.status));
const canRestart = computed(() => ['Finished', 'Aborted', 'Error'].includes(selectedSim.value?.status));
const canDelete = computed(() => ['Finished', 'Aborted', 'Error'].includes(selectedSim.value?.status));

// Acciones
const handlePlay = () => {
  if (canPlay.value && selectedSim.value) {
    selectedSim.value.status = 'Running';
    syncDatabase();
  }
};

const handlePause = () => {
  if (canPause.value && selectedSim.value) {
    selectedSim.value.status = 'Paused';
    syncDatabase();
  }
};

const handleStop = () => {
  if (canStop.value && selectedSim.value) {
    selectedSim.value.status = 'Aborted';
    syncDatabase();
  }
};

const handleRestart = () => {
  if (canRestart.value && selectedSim.value) {
    const basePrefix = selectedSim.value.simulation_id.substring(0, selectedSim.value.simulation_id.lastIndexOf('-') + 1);
    
    const relatedSims = simulationsList.value.filter(s => s.simulation_id.startsWith(basePrefix));
    let nextNum = 1;
    if (relatedSims.length > 0) {
      const nums = relatedSims.map(s => parseInt(s.simulation_id.split('-').pop() || '0', 10));
      nextNum = Math.max(...nums) + 1;
    }

    const newSimId = `${basePrefix}${nextNum.toString().padStart(3, '0')}`;
    
    const newSim = JSON.parse(JSON.stringify(selectedSim.value));
    newSim.simulation_id = newSimId;
    newSim.status = 'Running';
    newSim.metadata.created_at = new Date().toISOString();
    newSim.metadata.updated_at = new Date().toISOString();

    simulationsList.value.unshift(newSim); 
    syncDatabase();
    selectedSimulationId.value = newSimId; 
  }
};

// --- ELIMINAR CON TOAST ---
const handleDelete = () => {
  if (canDelete.value && selectedSim.value) {
    const idToDelete = selectedSimulationId.value; // Guardamos el ID antes de borrarlo
    const isConfirmed = confirm(`Are you sure you want to delete ${idToDelete}?`);
    
    if (isConfirmed) {
      simulationsList.value = simulationsList.value.filter(s => s.simulation_id !== idToDelete);
      selectedSimulationId.value = null;
      syncDatabase();

      // Mostramos el Toast dinámico de éxito
      toastSimulationId.value = idToDelete as string;
      toastAction.value = 'deleted';
      showToast.value = true;

      // Ocultamos el Toast después de 3.5 segundos
      setTimeout(() => { showToast.value = false; }, 3500);
    }
  }
};
</script>

<template>
  <div class="executor-view">
    <nav class="breadcrumbs">
      <span>Simulation Environment</span> &gt; 
      <span class="active">Simulations Overview</span>
    </nav>

    <div class="top-nav">
      <button class="btn-back" @click="$router.back()">&lt; Back</button>
      <button class="btn-primary" @click="$router.push('/')">Design</button>
    </div>

    <div class="toolbar-section">
      <div class="search-input">
        <input type="text" placeholder="Search by Simulation ID or Pipeline ID..." v-model="searchQuery" />
        <span class="search-icon"><img src="/Search.svg"></span>
      </div>
      
      <div class="action-buttons">
        <button class="btn-action" :class="{ disabled: !canPlay }" @click="handlePlay">
          <img src="/actions/Play.svg" alt="Play"> Play
        </button>
        <button class="btn-action" :class="{ disabled: !canPause }" @click="handlePause">
          <img src="/actions/Pause.svg" alt="Pause"> Pause
        </button>
        <button class="btn-action" :class="{ disabled: !canStop }" @click="handleStop">
          <img src="/actions/Stop.svg" alt="Stop"> Stop
        </button>
        <button class="btn-action" :class="{ disabled: !canRestart }" @click="handleRestart">
          <img src="/actions/Restart.svg" alt="Restart"> Restart
        </button>
        <button class="btn-action" :class="{ disabled: !canDelete }" @click="handleDelete">
          <img src="/actions/Delete.svg" alt="Delete"> Delete
        </button>
      </div>
    </div>

    <div class="table-container">
      <table class="data-grid">
        <thead>
          <tr>
            <!-- <th>Simulation ID</th>
            <th>Problem ID / Title</th>
            <th>Mission Characterization ID</th>
            <th>Baseline Mission</th>
            <th>Operation Level</th>
            <th>Alternatives</th>
            <th>Excursions</th>
            <th>Pipeline ID</th>
            <th>Pipeline Name / Purpose</th>
            <th>Status</th> -->
            <th>Simulation ID</th>
            <th>Pipeline ID</th>
            <th>Status</th>
            <th>Created At</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="filteredSimulations.length === 0">
            <td colspan="10" class="empty-state">No simulations found.</td>
          </tr>
          <tr 
            v-for="sim in filteredSimulations" 
            :key="sim.simulation_id"
            :class="{ 'selected-row': selectedSimulationId === sim.simulation_id }"
            @click="toggleSelection(sim.simulation_id)"
          >
            <td class="fw-bold text-teal">{{ sim.simulation_id }}</td>
            <td>{{ sim.pipeline_id }}</td>
            <td>
              <span class="status-badge" :class="sim.status.toLowerCase()">
                <span v-if="['Running', 'Finished', 'Error'].includes(sim.status)" class="status-dot"></span>
                {{ sim.status }}
              </span>
            </td>
            <td class="text-gray">{{ formatDate(sim.metadata.created_at) }}</td>
            <!-- <td>
              <button class="btn-details" @click.stop>View Details</button>
            </td> -->
          </tr>
        </tbody>
      </table>
    </div>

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
            <p><strong>{{ toastSimulationId }}</strong> {{ toastAction }}</p>
          </div>
          <button class="toast-close" @click="showToast = false">✕</button>
        </div>
      </transition>
    </Teleport>

  </div>
</template>

<style scoped src="./PipelineExecutor.css"></style>