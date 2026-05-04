<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';

const route = useRoute();
const router = useRouter();

const simulationId = route.params.id as string;
const simulation = ref<any>(null);
const pipeline = ref<any>(null);

const BACKEND_URL = 'http://labserver05.lab.dit.upm.es:5667';
const executionData = ref<any>(null);

// Mario 4/5/26
const selectedTaskId = ref<string | null>(null);
const executionLogs = ref<any[]>([]);
const logsLoading = ref(false);

// Reloj interno para animar el progreso
const currentTime = ref(Date.now());
let timer: any = null;
let executionPoller: any = null;

const loadExecutionData = async (executionId: string) => {
  try {
    const response = await fetch(`${BACKEND_URL}/executions/${executionId}`);
    if (!response.ok) throw new Error(`Error loading execution: ${response.status}`);
    executionData.value = await response.json();
  } catch (error) {
    console.error('Error loading execution data from backend:', error);
  }
};


const loadTaskLogs = async (executionId: string, taskId: string) => {
  try {
    logsLoading.value = true;

    const response = await fetch(`${BACKEND_URL}/executions/${executionId}/logs/${taskId}`);
    if (!response.ok) throw new Error(`Error loading logs: ${response.status}`);

    const data = await response.json();
    executionLogs.value = data.log_lines || [];
  } catch (error) {
    console.error('Error loading execution logs from backend:', error);
    executionLogs.value = [];
  } finally {
    logsLoading.value = false;
  }
};


const buildExpectedTaskId = (node: any) => {
  const modelPart = node.node_type || node.modelId || node.id;
  const nodePart = node.node_id || node.instanceId || node.id;
  return `ejecutar_${modelPart}_${nodePart}`;
};

const selectNodeAndLoadLogs = async (node: any) => {
  if (!simulation.value?.execution_id) return;

  const taskId = buildExpectedTaskId(node);
  selectedTaskId.value = taskId;

  await loadTaskLogs(simulation.value.execution_id, taskId);
};

// --- NUEVO: Función para descargar el diseño del Pipeline ---
// --- Función a prueba de bombas para descargar el diseño del Pipeline ---
const loadPipelineData = async (pId: string) => {
  try {
    let backendPipes: any[] = [];
    try {
      const res = await fetch(`${BACKEND_URL}/pipelines/all`);
      if (res.ok) {
        const data = await res.json();
        
        // EL ARREGLO MAESTRO: Si es un diccionario, rescatamos la "llave" y la metemos como ID
        if (Array.isArray(data)) {
          backendPipes = data;
        } else {
          backendPipes = Object.entries(data).map(([key, value]: [string, any]) => {
            return {
              ...value,
              // Si no tiene id propio, le asignamos la llave del diccionario
              pipeline_id: value.pipeline_id || value.name || key 
            };
          });
        }
      }
    } catch (e) {
      console.warn("No se pudo conectar al backend para leer pipelines.");
    }

    let localPipes: any[] = [];
    try {
      const db1 = JSON.parse(localStorage.getItem('pipelines_user_db') || '[]');
      const db2 = JSON.parse(localStorage.getItem('pipelines_db') || '[]');
      localPipes = [...db1, ...db2]; // Juntamos todo
    } catch(e) {}

    // Juntamos locales y backend
    const allPipelines = [...localPipes, ...backendPipes];
    
    // Ahora sí encontrará la llave porque la hemos rescatado
    pipeline.value = allPipelines.find(p => 
      p && ((p.pipeline_id === pId) || (p.name === pId))
    ) || null;

    console.log("🕵️ Pipeline ID buscado:", pId);
    console.log("🕵️ Pipeline encontrado:", pipeline.value);

  } catch (error) {
    console.error("Error cargando la definición del pipeline:", error);
  }
};

// CAMBIO 2: Añade esta variable computed para normalizar las listas
const actualPipelineNodes = computed(() => {
  if (!pipeline.value) return [];
  // Soporta tanto la versión rica (pipeline_nodes) como la del backend (nodes)
  return pipeline.value.pipeline_nodes || pipeline.value.nodes || [];
});

onMounted(async () => {
  // 1. Cargar la simulación actual
  const savedSims = localStorage.getItem('simulations_db');
  if (savedSims) {
    const sims = JSON.parse(savedSims);
    simulation.value = sims.find((s: any) => s.simulation_id === simulationId) || null;
  }

  // 2. Cargar la ejecución del backend
  if (simulation.value?.execution_id) {
    await loadExecutionData(simulation.value.execution_id);
    executionPoller = setInterval(async () => {
      await loadExecutionData(simulation.value.execution_id);
    }, 3000);
  }

  // 3. Cargar el diseño del pipeline (Backend + Caché Local)
  const pId = simulation.value?.pipeline_id || simulation.value?.pipeline_name;
  if (pId) {
    await loadPipelineData(pId);
  }

  if (simulation.value?.execution_id && actualPipelineNodes.value.length > 0) {
    await selectNodeAndLoadLogs(actualPipelineNodes.value[0]);
  }

  // 4. Arrancar el reloj visual
  timer = setInterval(() => {
    currentTime.value = Date.now();
  }, 1000);
});

onUnmounted(() => {
  if (timer) clearInterval(timer);
  if (executionPoller) clearInterval(executionPoller);
});

const goToDesign = () => {
  router.push('/');
};

const syncDatabase = () => {
  const savedSims = localStorage.getItem('simulations_db');
  if (savedSims && simulation.value) {
    let sims = JSON.parse(savedSims);
    const index = sims.findIndex((s: any) => s.simulation_id === simulationId);
    if (index !== -1) {
      sims[index] = simulation.value;
      localStorage.setItem('simulations_db', JSON.stringify(sims));
    }
  }
};

// --- LÓGICA DE ESTADOS Y BOTONES ---
/*const canPlay = computed(() => simulation.value?.status === 'Paused');
const canPause = computed(() => simulation.value?.status === 'Running');
const canStop = computed(() => ['Running', 'Paused'].includes(simulation.value?.status));
const canRestart = computed(() => ['Finished', 'Aborted', 'Error'].includes(simulation.value?.status));
const canDelete = computed(() => ['Finished', 'Aborted', 'Error'].includes(simulation.value?.status));
*/

const currentExecutionStatus = computed(() => {
  return (executionData.value?.status || simulation.value?.status || '').toLowerCase();
});

const canPlay = computed(() => currentExecutionStatus.value === 'paused');
const canPause = computed(() => currentExecutionStatus.value === 'running');
const canStop = computed(() => ['running', 'paused'].includes(currentExecutionStatus.value));
const canRestart = computed(() => ['success', 'finished', 'aborted', 'error', 'failed'].includes(currentExecutionStatus.value));
const canDelete = computed(() => ['success', 'finished', 'aborted', 'error', 'failed'].includes(currentExecutionStatus.value));



const handlePlay = () => { 
  if (canPlay.value) { 
    simulation.value.status = 'Running'; 
    if (simulation.value.metadata) simulation.value.metadata.updated_at = new Date().toISOString();
    syncDatabase(); 
  } 
};
const handlePause = () => { if (canPause.value) { simulation.value.status = 'Paused'; syncDatabase(); } };
const handleStop = () => { if (canStop.value) { simulation.value.status = 'Aborted'; syncDatabase(); } };
const handleRestart = () => { 
  if (canRestart.value) { 
    simulation.value.status = 'Running'; 
    if (simulation.value.metadata) simulation.value.metadata.updated_at = new Date().toISOString();
    syncDatabase(); 
  } 
};
const handleDelete = () => {
  if (canDelete.value) {
    const isConfirmed = confirm(`Are you sure you want to delete ${simulationId}?`);
    if (isConfirmed) {
      const savedSims = localStorage.getItem('simulations_db');
      if (savedSims) {
        let sims = JSON.parse(savedSims);
        sims = sims.filter((s: any) => s.simulation_id !== simulationId);
        localStorage.setItem('simulations_db', JSON.stringify(sims));
      }
      router.push('/execution/simulations');
    }
  }
};

// --- MAPEO DE ESTADOS DE NODO (Airflow -> Vue) ---
/* const executionStepStatusMap = computed(() => {
  const statusMap: Record<string, string> = {};
  if (!executionData.value?.steps) return statusMap;

  executionData.value.steps.forEach((step: any) => {
    // Guardamos tanto por ID de instancia como por tipo de modelo para que no falle
    if (step.id) statusMap[step.id] = step.status;
    if (step.modelId) statusMap[step.modelId] = step.status;
  });

  return statusMap;
});
*/
const executionStepStatusMap = computed(() => {
  const statusMap: Record<string, string> = {};
  if (!executionData.value?.steps) return statusMap;

  executionData.value.steps.forEach((step: any) => {
    if (step.task_id) statusMap[step.task_id] = step.state;
  });

  return statusMap;
});


/*const getNodeStatusClass = (node: any) => {
  // 1. Escudo protector: Si el nodo no existe aún, no hacemos nada
  if (!node) return '';

  // 2. Buscamos el ID del nodo en las posibles variables
  const idToMatch = node.instanceId || node.node_id || node.id;
  const typeToMatch = node.node_type || node.modelId;
  
  // 3. Buscamos su estado en el mapa de ejecución
  let status = executionStepStatusMap.value[idToMatch] || executionStepStatusMap.value[typeToMatch];

  // 4. Si Airflow/Backend aún no ha mandado el estado, lo dejamos en blanco
  if (!status) return '';

  // 5. Normalizamos a minúsculas para evitar errores ('Running' vs 'running')
  const s = status.toLowerCase();
  
  if (s === 'success' || s === 'finished') return 'success';
  if (s === 'running') return 'running';
  if (s === 'failed' || s === 'error') return 'failed';
  if (s === 'queued') return 'queued';

  return '';
};
*/

const getNodeStatusClass = (node: any) => {
  if (!node) return '';

  const expectedTaskId = buildExpectedTaskId(node);
  const status = executionStepStatusMap.value[expectedTaskId];

  if (!status) return '';

  const s = status.toLowerCase();

  if (s === 'success' || s === 'finished') return 'success';
  if (s === 'running') return 'running';
  if (s === 'failed' || s === 'error') return 'failed';
  if (s === 'queued') return 'queued';

  return '';
};

// --- CONTROLES DEL CANVAS ---
const showSearch = ref(false);
const canvasSearchQuery = ref('');

const handleHelpAlert = () => { alert('Preguntar para que sirvo :)'); };
const zoomIn = () => { console.log('Zoom in'); };
const zoomOut = () => { console.log('Zoom out'); };
const toggleFullscreen = () => { console.log('Toggle fullscreen'); };

// --- EXTRACCIÓN DE DATOS DEL JSON ---
const aggregatedData = computed(() => {
  const data = { inputs: [] as string[], outputs: [] as string[], params: [] as string[] };
  // Usamos actualPipelineNodes en lugar de pipeline.value.pipeline_nodes
  if (actualPipelineNodes.value.length === 0) return data;

  actualPipelineNodes.value.forEach((node: any) => {
    if (node.inputs) data.inputs.push(...node.inputs);
    if (node.outputs) data.outputs.push(...node.outputs);
    if (node.parameters || node.node_parameters) {
      data.params.push(...Object.keys(node.parameters || node.node_parameters));
    }
  });

  data.inputs = data.inputs.filter((item, index) => data.inputs.indexOf(item) === index);
  data.outputs = data.outputs.filter((item, index) => data.outputs.indexOf(item) === index);
  data.params = data.params.filter((item, index) => data.params.indexOf(item) === index);
  
  if (data.inputs.length === 0) data.inputs = ['Threat Likelihood vectors'];
  if (data.outputs.length === 0) data.outputs = ['Risk Matrix'];
  if (data.params.length === 0) data.params = ['CIA weights', 'CVSS means'];

  return data;
});
</script>

<template>
  <div class="detailed-executor-view">
    <nav class="breadcrumbs">
      <span class="clickable" @click="goToDesign">Simulation Environment</span> &gt; 
      <span class="clickable" @click="$router.back()">Simulations Overview</span> &gt; 
      <span class="active">{{ simulationId }}</span>
    </nav>

    <div class="top-nav">
      <button class="btn-back" @click="$router.back()">&lt; Back</button>
      <button class="btn-primary" @click="goToDesign">Design</button>
    </div>

    <div class="header-actions">
      <h2>
        {{ simulationId }} 
        <span class="text-gray fw-normal">
          ({{ simulation?.mission_characterization_id || 'MS-SILENTNODE-2025-01' }})
        </span>
      </h2>
      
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

    <div class="main-grid">
      <div class="left-col">
        
        <div class="panel canvas-panel">
          <h3>Mission Analysis Pipeline</h3>
          
          <div class="canvas-controls">
            <button @click="handleHelpAlert">
              <img src="/actions/BotonQueNoSeQueHace.svg" alt="Ayuda">
            </button>
            <div class="search-wrapper">
              <button class="search-icon" @click="showSearch = !showSearch">
                <img src="/Search.svg" alt="Search">
              </button>
              <input 
                v-if="showSearch" 
                v-model="canvasSearchQuery" 
                type="text" 
                placeholder="Find model..." 
                class="canvas-search-input"
              />
            </div>
            <button @click="zoomIn">+</button>
            <button @click="zoomOut">-</button>
            <button @click="toggleFullscreen">⛶</button>
          </div>

          <div class="mock-canvas" v-if="actualPipelineNodes.length > 0">
            <div class="node-circle start"></div>
            
            <template v-for="(node, index) in actualPipelineNodes" :key="node.instanceId || node.id || index">
              <div class="line"></div>
              <!-- <div class="node-box" :class="getNodeStatusClass(node)">
                {{ node.name || node.node_name || node.modelId || 'Unknown Node' }}
              </div>
              -->
              <div 
              class="node-box" 
              :class="[getNodeStatusClass(node), { 'selected-node': selectedTaskId === buildExpectedTaskId(node) }]"
              @click="selectNodeAndLoadLogs(node)"
              >
              {{ node.name || node.node_name || node.modelId || 'Unknown Node' }}
              </div>
              
            </template>
          </div>
          
          <div class="mock-canvas" v-else>
            <p style="color: #64748B; font-size: 13px;">No pipeline data available...</p>
          </div>
        </div>

        <div class="bottom-row">
          <div class="panel steps-panel">
            <h3>Simulation Steps</h3>
            <div class="steps-list" v-if="actualPipelineNodes.length > 0">
              <span 
                v-for="(node, index) in actualPipelineNodes" 
                :key="'step-' + (node.instanceId || node.id || index)" 
                class="step-badge"
                :class="[getNodeStatusClass(node), { 'selected-node': selectedTaskId === buildExpectedTaskId(node) }]"
                @click="selectNodeAndLoadLogs(node)"
              >
                {{ node.name || node.node_name || node.modelId || 'Unknown Node' }}
              </span> 
            </div>
          </div>

          <div class="panel chart-panel">
            <h3>Simulation Resource Usage</h3>
            <div class="chart-legend">
              <span>CPU = 10% 1GHz</span>
              <span>Memory = 50% 8/16 GB</span>
              <span>Network I/O = 50%/50% 10/10Mbps</span>
            </div>
            
            <div class="chart-area">
              <div class="y-axis">
                <span>50</span><span>40</span><span>30</span><span>20</span><span>10</span><span>0</span>
              </div>
              <svg viewBox="0 0 500 150" preserveAspectRatio="none" class="mock-chart-svg">
                <path d="M0,150 L0,120 L40,60 L80,110 L120,80 L140,100 L170,40 L190,80 L220,50 L250,100 L260,70 L290,120 L310,60 L340,110 L360,120 L380,70 L400,100 L420,50 L450,80 L480,20 L500,60 L500,150 Z" fill="#4B6A88" />
                <line x1="0" y1="30" x2="500" y2="30" stroke="#E2E8F0" stroke-width="1" />
                <line x1="0" y1="60" x2="500" y2="60" stroke="#E2E8F0" stroke-width="1" />
                <line x1="0" y1="90" x2="500" y2="90" stroke="#E2E8F0" stroke-width="1" />
                <line x1="0" y1="120" x2="500" y2="120" stroke="#E2E8F0" stroke-width="1" />
              </svg>
            </div>
          </div>
        </div>
      </div>

      <div class="right-col panel">
        <h3>Simulation Overview</h3>
        
        <div class="data-group">
          <label>Execution Status</label>
          <div>
            <span class="status-badge" :class="executionData?.status?.toLowerCase() || simulation?.status?.toLowerCase() || 'paused'">
                 {{ executionData?.status || simulation?.status || 'Paused' }}
            </span>
          </div>
        </div>

        <div class="data-group">
          <label>Input Data Samples</label>
          <div class="tags-container">
            <span v-for="tag in aggregatedData.inputs" :key="tag" class="data-tag">{{ tag }}</span>
          </div>
        </div>

        <div class="data-group">
          <label>Output Data Samples</label>
          <div class="tags-container">
            <span v-for="tag in aggregatedData.outputs" :key="tag" class="data-tag">{{ tag }}</span>
          </div>
        </div>

        <div class="data-group">
          <label>Intermediate Variables and Parameters</label>
          <div class="tags-container">
            <span v-for="tag in aggregatedData.params" :key="tag" class="data-tag">{{ tag }}</span>
          </div>
        </div>

        <div class="data-group">
          <label>Execution Error traces</label>
          <div class="error-table-container">
            <div class="search-box">
              <select><option>Search</option></select>
            </div>
            <table class="error-table">
              <thead>
                <tr>
                  <th>Timestamp</th>
                  <th>Error ID</th>
                  <th>Error Type</th>
                  <th>Error Name</th>
                  <th>Error Level</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>2025-11-20T<br>11:33:03+00:00</td>
                  <td>000-000-001</td>
                  <td>Error Type</td>
                  <td>Error Name</td>
                  <td>Low</td>
                </tr>
                <tr>
                  <td>2025-11-20T<br>11:33:03+00:00</td>
                  <td>000-000-002</td>
                  <td>Error Type</td>
                  <td>Error Name</td>
                  <td>Low</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <div class="data-group logs-group">
          <label>Execution Logs</label>
          <!-- 
          <div class="logs-container">
            <div>2025-11-20T11:33:03+00:00 node-3 kubelet[1284]: INFO Starting container runtime sync loop</div>
            <div>2025-11-20T11:33:03+00:00 node-3 kubelet[1284]: INFO Pulling image "app-lore:1.2.3"</div>
            <div>2025-11-20T11:33:04+00:00 containerd[932]: INFO Downloaded layer sha256:12afc9... dolor sit amet</div>
            <div>2025-11-20T11:33:05+00:00 containerd[932]: INFO Unpacked image app-lore:1.2.3 successfully</div>
            <div>2025-11-20T11:33:05+00:00 kubelet[1284]: INFO Created container app-lore-6c4f5d7b8f-9tm2k</div>
            <br>
            <div>2025-11-20T11:33:06+00:00 app-lore[1]: INFO loreipsum init: consectetur adipiscing elit</div>
            <div>2025-11-20T11:33:07+00:00 app-lore[1]: INFO Connecting to db db-lore-0.lore-space.svc.cluster.local</div>
            <div>2025-11-20T11:33:07+00:00 app-lore[1]: INFO Database connection established in 142ms</div>
          </div>
          -->

          <div class="logs-container">
            <div v-if="logsLoading">Loading logs...</div>
            <template v-else-if="executionLogs.length > 0">
              <div v-for="(line, index) in executionLogs" :key="index">
                <template v-if="typeof line === 'string'">
                  {{ line }}
                </template>
                <template v-else>
                  {{ line.timestamp ? line.timestamp + ' ' : '' }}{{ line.event || JSON.stringify(line) }}
                </template>
              </div>
            </template>
            <div v-else>No logs available for this task.</div>
            </div>
        </div>

      </div>
    </div>
  </div>
</template>

<style scoped src="./DetailedViewExecutor.css"></style>