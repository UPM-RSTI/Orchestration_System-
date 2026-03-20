<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();
const simulationsList = ref<any[]>([]);
const searchQuery = ref('');
const selectedSimulationId = ref<string | null>(null);

const showToast = ref(false);
const toastSimulationId = ref('');
const toastAction = ref('');

// Variable para guardar el temporizador
let statusCheckInterval: any = null;

onMounted(() => {
  loadSimulations();
  
  // Revisar cada 5 segundos si alguna simulación ha terminado
  statusCheckInterval = setInterval(checkRunningSimulations, 5000);
});

onUnmounted(() => {
  // Limpiar el temporizador al salir de la vista
  if (statusCheckInterval) clearInterval(statusCheckInterval);
});

const loadSimulations = () => {
  const savedSims = localStorage.getItem('simulations_db');
  if (savedSims) {
    try {
      // Cargamos de antiguo a nuevo (las nuevas aparecen abajo)
      simulationsList.value = JSON.parse(savedSims).sort((a: any, b: any) => {
        return new Date(a.metadata.created_at).getTime() - new Date(b.metadata.created_at).getTime();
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

// --- LÓGICA AUTOMÁTICA DE 1 MINUTO ---
const checkRunningSimulations = () => {
  let hasChanges = false;
  const now = new Date().getTime();

  simulationsList.value.forEach(sim => {
    if (sim.status === 'Running') {
      // Usamos updated_at (o created_at si no existe) para saber cuándo empezó a correr
      const startTime = new Date(sim.metadata?.updated_at || sim.metadata?.created_at).getTime();
      const diffInMilliseconds = now - startTime;

      // Si ha pasado más de 1 minuto (60000 milisegundos)
      if (diffInMilliseconds >= 60000) {
        sim.status = 'Finished';
        if (sim.metadata) {
          sim.metadata.updated_at = new Date().toISOString();
        }
        hasChanges = true;
      }
    }
  });

  if (hasChanges) {
    syncDatabase(); // Guardamos si alguna ha cambiado a Finished
  }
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
    // Actualizamos el tiempo para que el minuto cuente desde que le damos a Play
    if (selectedSim.value.metadata) {
      selectedSim.value.metadata.updated_at = new Date().toISOString();
    }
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
    // Solo reiniciamos su estado a Running (sin crear fila nueva)
    selectedSim.value.status = 'Running';
    // Reseteamos el temporizador para que vuelva a contar 1 minuto
    if (selectedSim.value.metadata) {
      selectedSim.value.metadata.updated_at = new Date().toISOString();
    }
    syncDatabase();
  }
};

// Acción de ir a detalles
const goToDetails = (id: string) => {
  router.push(`/execution/simulations/${id}`);
};

// --- ELIMINAR CON TOAST ---
const handleDelete = () => {
  if (canDelete.value && selectedSim.value) {
    const idToDelete = selectedSimulationId.value; 
    const isConfirmed = confirm(`Are you sure you want to delete ${idToDelete}?`);
    
    if (isConfirmed) {
      simulationsList.value = simulationsList.value.filter(s => s.simulation_id !== idToDelete);
      selectedSimulationId.value = null;
      syncDatabase();

      toastSimulationId.value = idToDelete as string;
      toastAction.value = 'deleted';
      showToast.value = true;

      setTimeout(() => { showToast.value = false; }, 3500);
    }
  }
};
</script>

<template>
  <div class="executor-view">
    <nav class="breadcrumbs">
      <span class="clickable">Simulation Environment</span> &gt; 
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
            <th>Created At</th>
            <th>Status</th>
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
            @dblclick="goToDetails(sim.simulation_id)"
          >
            <td class="fw-bold text-teal">{{ sim.simulation_id }}</td>
            <td>{{ sim.pipeline_id }}</td>
            <td class="text-gray">{{ formatDate(sim.metadata.created_at) }}</td>
            <td>
              <span class="status-badge" :class="sim.status.toLowerCase()">
                {{ sim.status }}
              </span>
            </td>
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