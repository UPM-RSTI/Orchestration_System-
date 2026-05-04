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

const BACKEND_URL = 'http://labserver05.lab.dit.upm.es:5667';
let statusCheckInterval: any = null;

onMounted(() => {
  loadSimulations();
  // Preguntamos a Airflow cada 3 segundos
  statusCheckInterval = setInterval(checkRunningSimulations, 3000);
});

onUnmounted(() => {
  if (statusCheckInterval) clearInterval(statusCheckInterval);
});

const loadSimulations = () => {
  const savedSims = localStorage.getItem('simulations_db');
  if (savedSims) {
    try {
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

// --- SINCRONIZACIÓN REAL CON AIRFLOW ---
const checkRunningSimulations = async () => {
  let hasChanges = false;

  for (const sim of simulationsList.value) {
    if (!sim.execution_id) continue;

    try {
      const response = await fetch(`${BACKEND_URL}/executions/${sim.execution_id}`);
      if (response.ok) {
        const data = await response.json();
        let newStatus = data.status;

        if (newStatus && newStatus.toLowerCase() === 'success') {
          newStatus = 'Finished';
        } else if (newStatus && newStatus.toLowerCase() === 'queued') {
          newStatus = 'Ready'; // <--- TRADUCCIÓN A READY
        } else if (newStatus) {
          newStatus = newStatus.charAt(0).toUpperCase() + newStatus.slice(1);
        }

        if (newStatus && sim.status !== newStatus) {
          sim.status = newStatus;
          if (sim.metadata) sim.metadata.updated_at = new Date().toISOString();
          hasChanges = true;
        }
      }
    } catch (e) {
      console.error(`Error conectando con Airflow para ${sim.execution_id}:`, e);
    }
  }

  if (hasChanges) {
    syncDatabase(); 
  }
};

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

const selectedSim = computed(() => 
  simulationsList.value.find(s => s.simulation_id === selectedSimulationId.value)
);

const currentExecutionStatus = computed(() => {
  return (selectedSim.value?.status || '').toLowerCase();
});

const canPlay = computed(() => ['paused', 'ready'].includes(currentExecutionStatus.value));
const canPause = computed(() => currentExecutionStatus.value === 'running');
const canStop = computed(() => ['running', 'paused'].includes(currentExecutionStatus.value));
// El botón Restart y Play se deshabilitan si ya ha terminado para evitar el "efecto temporizador"
const canRestart = computed(() => false); 
const canDelete = computed(() => ['ready', 'success', 'finished', 'aborted', 'error', 'failed'].includes(currentExecutionStatus.value));

const handlePlay = async () => {
  if (canPlay.value && selectedSim.value) {
    try {
      // 1. Buscamos el diseño del pipeline guardado en local
      const pId = selectedSim.value.pipeline_id || selectedSim.value.pipeline_name;
      const db1 = JSON.parse(localStorage.getItem('pipelines_user_db') || '[]');
      const db2 = JSON.parse(localStorage.getItem('pipelines_db') || '[]');
      const allPipelines = [...db1, ...db2];
      
      const pipeline = allPipelines.find((p: any) => p.pipeline_id === pId || p.name === pId);
      
      if (!pipeline) {
        alert("No se encontró el diseño del pipeline para esta simulación.");
        return;
      }

      // 2. Preparamos la carga útil (payload)
      const rawNodes = pipeline.pipeline_nodes || pipeline.nodes || [];
      const nodesPayload = rawNodes.map((node: any) => ({
        id: String(node.instanceId || node.id || node.node_id),
        modelId: node.id || node.node_type || node.modelId
      }));

      const rawEdges = pipeline.pipeline_connections || pipeline.edges || [];
      const edgesPayload = rawEdges.map((conn: any) => ({
        source: String(conn.source || conn.source_node_id),
        target: String(conn.target || conn.target_node_id)
      }));

      // 3. Disparamos a FastAPI
      const response = await fetch(`${BACKEND_URL}/executions`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          pipelineName: pId,
          nodes: nodesPayload,
          edges: edgesPayload
        })
      });

      if (!response.ok) {
        throw new Error(`La ejecución falló: ${response.status}`);
      }

      const executionResult = await response.json();

      // 4. Actualizamos el estado real
      selectedSim.value.execution_id = executionResult.execution_id;
      selectedSim.value.status = 'Running';
      if (selectedSim.value.metadata) {
        selectedSim.value.metadata.updated_at = new Date().toISOString();
      }

      syncDatabase();

    } catch (error) {
      console.error('Error al iniciar la ejecución:', error);
      alert('Fallo al conectar con el backend para iniciar Airflow. Comprueba la consola.');
    }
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
  alert("Para reiniciar una simulación terminada, créala de nuevo desde el Design. Airflow ya completó esta ejecución.");
};

const goToDetails = (id: string) => {
  router.push(`/execution/simulations/${id}`);
};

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

