<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();
const simulationsList = ref<any[]>([]);
const searchQuery = ref('');
const selectedSimulationId = ref<string | null>(null);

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

// --- LÓGICA DE BOTONES Y ESTADOS (Basado en el YAML) ---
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
    // Buscar el siguiente número para esta simulación
    const basePrefix = selectedSim.value.simulation_id.substring(0, selectedSim.value.simulation_id.lastIndexOf('-') + 1);
    
    const relatedSims = simulationsList.value.filter(s => s.simulation_id.startsWith(basePrefix));
    let nextNum = 1;
    if (relatedSims.length > 0) {
      const nums = relatedSims.map(s => parseInt(s.simulation_id.split('-').pop() || '0', 10));
      nextNum = Math.max(...nums) + 1;
    }

    const newSimId = `${basePrefix}${nextNum.toString().padStart(3, '0')}`;
    
    // Crear copia exacta pero en Running
    const newSim = JSON.parse(JSON.stringify(selectedSim.value));
    newSim.simulation_id = newSimId;
    newSim.status = 'Running';
    newSim.metadata.created_at = new Date().toISOString();
    newSim.metadata.updated_at = new Date().toISOString();

    simulationsList.value.unshift(newSim); // Añadir al principio
    syncDatabase();
    selectedSimulationId.value = newSimId; // Seleccionar la nueva
  }
};

const handleDelete = () => {
  if (canDelete.value && selectedSim.value) {
    const isConfirmed = confirm(`Are you sure you want to delete ${selectedSimulationId.value}?`);
    if (isConfirmed) {
      simulationsList.value = simulationsList.value.filter(s => s.simulation_id !== selectedSimulationId.value);
      selectedSimulationId.value = null;
      syncDatabase();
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
        <span class="search-icon"><img src="/public/Search.svg"></span>
      </div>
      
      <div class="action-buttons">
        <button class="btn-action" :class="{ disabled: !canPlay }" @click="handlePlay">
          <img src="/public/actions/Play.svg" alt="Play"> Play
        </button>
        <button class="btn-action" :class="{ disabled: !canPause }" @click="handlePause">
          <img src="/public/actions/Pause.svg" alt="Pause"> Pause
        </button>
        <button class="btn-action" :class="{ disabled: !canStop }" @click="handleStop">
          <img src="/public/actions/Stop.svg" alt="Stop"> Stop
        </button>
        <button class="btn-action" :class="{ disabled: !canRestart }" @click="handleRestart">
          <img src="/public/actions/Restart.svg" alt="Restart"> Restart
        </button>
        <button class="btn-action" :class="{ disabled: !canDelete }" @click="handleDelete">
          <img src="/public/actions/Delete.svg" alt="Delete"> Delete
        </button>
      </div>
    </div>

    <div class="table-container">
      <table class="data-grid">
        <thead>
          <tr>
            <th>Simulation ID</th>
            <th>Problem ID / Title</th>
            <th>Mission Characterization ID</th>
            <th>Baseline Mission</th>
            <th>Operation Level</th>
            <th>Alternatives</th>
            <th>Excursions</th>
            <th>Pipeline ID</th>
            <th>Pipeline Name / Purpose</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="filteredSimulations.length === 0">
            <td colspan="5" class="empty-state">No simulations found.</td>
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
            <td>
              <button class="btn-details" @click.stop>View Details</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<style scoped>
.executor-view {
  display: flex;
  flex-direction: column;
  gap: 16px;
  height: 100%;
}

.breadcrumbs { font-size: 12px; color: #0F92A3; }
.breadcrumbs .active { color: #334155; }

.top-nav { display: flex; justify-content: space-between; align-items: center; }
.btn-back { background: none; border: none; color: #0F92A3; font-weight: 500; cursor: pointer; padding: 0; }
.btn-primary { background: #0F92A3; color: white; border: none; padding: 6px 16px; border-radius: 4px; font-weight: 500; cursor: pointer; }
.btn-primary:hover { background: #0d7a8a; }

/* TOOLBAR STYLES */
.toolbar-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: white;
  padding: 12px 16px;
  border: 1px solid #CBD5E1;
  border-radius: 8px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.05);
}

.search-input {
  position: relative;
  width: 300px;
}
.search-input input {
  width: 100%;
  padding: 8px 12px 8px 32px;
  border: 1px solid #CBD5E1;
  border-radius: 4px;
  font-size: 13px;
  outline: none;
}
.search-input input:focus { border-color: #0F92A3; }
.search-icon { position: absolute; left: 10px; top: 50%; transform: translateY(-50%); font-size: 14px; opacity: 0.5; }

.action-buttons {
  display: flex;
  gap: 8px;
}
.btn-action {
  background: white;
  border: 1px solid #CBD5E1;
  color: #334155;
  padding: 6px 12px;
  border-radius: 4px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 6px;
  transition: all 0.2s;
}
.btn-action:hover:not(.disabled) {
  border-color: #0F92A3;
  color: #0F92A3;
  background-color: #F0FBFC;
}
.btn-action.disabled {
  opacity: 0.4;
  cursor: not-allowed;
  background: #F8FAFB;
}

/* TABLE STYLES */
.table-container {
  background: white;
  border: 1px solid #CBD5E1;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 1px 3px rgba(0,0,0,0.05);
}

.data-grid { width: 100%; border-collapse: collapse; text-align: left; }
.data-grid th { background: #F8FAFB; padding: 12px 16px; font-size: 13px; color: #64748B; font-weight: 600; border-bottom: 1px solid #CBD5E1; }
.data-grid td { padding: 16px; font-size: 13px; color: #1E293B; border-bottom: 1px solid #F1F5F9; vertical-align: middle; cursor: pointer; }
.data-grid tr:last-child td { border-bottom: none; }
.data-grid tr:hover td { background-color: #F8FAFB; }

/* Fila Seleccionada */
.data-grid tr.selected-row td {
  background-color: #E0F7FA;
  border-bottom-color: #0F92A3;
}

.fw-bold { font-weight: 600; }
.text-teal { color: #0F92A3; }
.text-gray { color: #64748B; }
.empty-state { text-align: center; color: #94A3B8; padding: 32px !important; font-style: italic; cursor: default !important; }

.btn-details {
  background: white;
  border: 1px solid #CBD5E1;
  color: #334155;
  padding: 4px 12px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
}
.btn-details:hover { border-color: #0F92A3; color: #0F92A3; }

/* Status Badges */
.status-badge { display: inline-flex; align-items: center; gap: 6px; padding: 4px 10px; border-radius: 12px; font-size: 12px; font-weight: 500; }
.status-dot { width: 6px; height: 6px; border-radius: 50%; }

.status-badge.running { background: #E0F2FE; color: #0369A1; }
.status-badge.running .status-dot { background: #0EA5E9; box-shadow: 0 0 0 2px rgba(14, 165, 233, 0.2); animation: pulse 1.5s infinite; }

.status-badge.finished { background: #DCFCE7; color: #15803D; }
.status-badge.finished .status-dot { background: #22C55E; }

.status-badge.error { background: #FEE2E2; color: #B91C1C; }
.status-badge.error .status-dot { background: #EF4444; }

.status-badge.paused { background: #FEF3C7; color: #B45309; }
.status-badge.aborted { background: #F1F5F9; color: #475569; }

@keyframes pulse {
  0% { box-shadow: 0 0 0 0 rgba(14, 165, 233, 0.4); }
  70% { box-shadow: 0 0 0 4px rgba(14, 165, 233, 0); }
  100% { box-shadow: 0 0 0 0 rgba(14, 165, 233, 0); }
}
</style>