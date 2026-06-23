<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';

const route = useRoute();
const router = useRouter();

const simulationId = route.params.id as string;
const simulation = ref<any>(null);
const pipeline = ref<any>(null);

const BACKEND_URL = 'http://localhost:5667';
const executionData = ref<any>(null);

const selectedTaskId = ref<string | null>(null);
const executionLogs = ref<any[]>([]);
const logsLoading = ref(false);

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

// --- RADAR EN TIEMPO REAL ---
let pollingInterval: ReturnType<typeof setInterval> | null = null;

/*const startPolling = () => {
  if (pollingInterval) return; 
  pollingInterval = setInterval(async () => {
    if (simulation.value && simulation.value.execution_id) {
      console.log("📡 Consultando estado en tiempo real...");
      await loadExecutionData(simulation.value.execution_id);
      
      const estadoActual = (simulation.value.status || '').toLowerCase();
      if (['success', 'finished', 'failed', 'error'].includes(estadoActual)) {
        stopPolling();
      }
    }
  }, 3000); 
};
*/
const startPolling = () => {
  if (pollingInterval) return; 

  pollingInterval = setInterval(async () => {
    if (simulation.value && simulation.value.execution_id) {
      console.log("📡 Consultando estado en tiempo real...");
      await loadExecutionData(simulation.value.execution_id);
      
      const estadoActual = currentExecutionStatus.value;

      if (['success', 'failed', 'aborted'].includes(estadoActual)) {
        stopPolling();
      }
    }
  }, 3000); 
};

const stopPolling = () => {
  if (pollingInterval) {
    clearInterval(pollingInterval);
    pollingInterval = null;
    console.log("🛑 Radar detenido.");
  }
};

/*const buildExpectedTaskId = (node: any) => {
  const modelPart = node.node_type || node.modelId || node.id;
  const rawNodePart = String(node.node_id || node.instanceId || node.id);
  const shortNodePart = rawNodePart.slice(-4);
  return `ejecutar_${modelPart}_${shortNodePart}`;
};

*/

const buildExpectedTaskId = (node: any) => {
  const modelPart = (node.node_type || node.modelId || node.id || '').toLowerCase();
  const rawNodePart = String(node.node_id || node.instanceId || node.id);
  
  // Usamos el ID completo tal y como lo genera el dag_factory.py de Airflow
  return `ejecutar_${modelPart}_${rawNodePart}`;
};

const selectNodeAndLoadLogs = async (node: any) => {
  if (!simulation.value?.execution_id) return;
  const taskId = buildExpectedTaskId(node);
  selectedTaskId.value = taskId;
  await loadTaskLogs(simulation.value.execution_id, taskId);
};

const loadPipelineData = async (pId: string) => {
  try {
    let backendPipes: any[] = [];
    try {
      const res = await fetch(`${BACKEND_URL}/pipelines/all`);
      if (res.ok) {
        const data = await res.json();
        if (Array.isArray(data)) {
          backendPipes = data;
        } else {
          backendPipes = Object.entries(data).map(([key, value]: [string, any]) => ({
            ...value,
            pipeline_id: value.pipeline_id || value.name || key 
          }));
        }
      }
    } catch (e) { console.warn("No se pudo conectar al backend."); }

    let localPipes: any[] = [];
    try {
      const db1 = JSON.parse(localStorage.getItem('pipelines_user_db') || '[]');
      const db2 = JSON.parse(localStorage.getItem('pipelines_db') || '[]');
      localPipes = [...db1, ...db2];
    } catch(e) {}

    const allPipelines = [...localPipes, ...backendPipes];
    pipeline.value = allPipelines.find(p => p && ((p.pipeline_id === pId) || (p.name === pId))) || null;
  } catch (error) {
    console.error("Error cargando la definición del pipeline:", error);
  }
};

const actualPipelineNodes = computed(() => {
  if (!pipeline.value) return [];
  return pipeline.value.pipeline_nodes || pipeline.value.nodes || [];
});

onMounted(async () => {
  const savedSims = localStorage.getItem('simulations_db');
  if (savedSims) {
    const sims = JSON.parse(savedSims);
    simulation.value = sims.find((s: any) => s.simulation_id === simulationId) || null;
  }

  if (simulation.value?.execution_id) {
    await loadExecutionData(simulation.value.execution_id);
  }

  const pId = simulation.value?.pipeline_id || simulation.value?.pipeline_name;
  if (pId) {
    await loadPipelineData(pId);
  }

  if (simulation.value?.execution_id && actualPipelineNodes.value.length > 0) {
    await selectNodeAndLoadLogs(actualPipelineNodes.value[0]);
  }

  timer = setInterval(() => { currentTime.value = Date.now(); }, 1000);
  
  if (simulation.value?.status === 'running') {
    startPolling();
  }
});

onUnmounted(() => {
  if (timer) clearInterval(timer);
  if (executionPoller) clearInterval(executionPoller);
  stopPolling();
});

const goToDesign = () => router.push('/');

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


const displayExecutionStatus = computed(() => {
  const s = currentExecutionStatus.value;

  if (s === 'ready') return 'Ready';
  if (s === 'running') return 'Running';
  if (s === 'success') return 'Success';
  if (s === 'failed') return 'Failed';
  if (s === 'paused') return 'Paused';
  if (s === 'aborted') return 'Aborted';

  return 'Ready';
});

/*const displayExecutionStatus = computed(() => {
  const rawStatus = executionData.value?.status || simulation.value?.status || 'Paused';
  if (rawStatus.toLowerCase() === 'success') return 'Finished';
  if (rawStatus.toLowerCase() === 'queued') return 'Ready';
  return rawStatus.charAt(0).toUpperCase() + rawStatus.slice(1);
});
*/
/*const currentExecutionStatus = computed(() => (executionData.value?.status || simulation.value?.status || '').toLowerCase());

const canPlay = computed(() => ['paused', 'ready'].includes(currentExecutionStatus.value));
const canPause = computed(() => currentExecutionStatus.value === 'running');
const canStop = computed(() => ['running', 'paused'].includes(currentExecutionStatus.value));
const canRestart = computed(() => ['success', 'finished', 'aborted', 'error', 'failed'].includes(currentExecutionStatus.value));
const canDelete = computed(() => ['success', 'finished', 'aborted', 'error', 'failed'].includes(currentExecutionStatus.value));

*/
const normalizeStatus = (status: string | undefined | null) => {
  const s = (status || '').toLowerCase();
  if (s === 'ready' || s === 'queued') return 'ready';
  if (s === 'running') return 'running';
  if (s === 'success' || s === 'finished') return 'success';
  if (s === 'failed' || s === 'error') return 'failed';
  if (s === 'paused') return 'paused';
  if (s === 'aborted' || s === 'stopped') return 'aborted';
  return s;
};

  const currentExecutionStatus = computed(() => { return normalizeStatus(executionData.value?.status || simulation.value?.status);});
  const canPlay = computed(() =>['ready', 'paused'].includes(currentExecutionStatus.value));
  const canPause = computed(() =>currentExecutionStatus.value === 'running');
  const canStop = computed(() =>['running', 'paused'].includes(currentExecutionStatus.value));
  const canRestart = computed(() =>['success', 'failed', 'aborted'].includes(currentExecutionStatus.value));
  const canDelete = computed(() =>['success', 'failed', 'aborted'].includes(currentExecutionStatus.value));

/*const handlePlay = async () => {
  if (canPlay.value && simulation.value) {
    try {
      const nodesPayload = actualPipelineNodes.value.map((node: any) => ({
        id: String(node.instanceId || node.id || node.node_id),
        modelId: node.id || node.node_type || node.modelId
      }));

      const rawEdges = pipeline.value?.pipeline_connections || pipeline.value?.edges || [];
      const edgesPayload = rawEdges.map((conn: any) => ({
        source: String(conn.source || conn.source_node_id),
        target: String(conn.target || conn.target_node_id)
      }));

      // BUCLE ANTI-404 MÁGICO
      let executionResult = null;
      for (let i = 0; i < 6; i++) {
        try {
          const response = await fetch(`${BACKEND_URL}/executions`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              pipelineName: simulation.value.pipeline_id || simulation.value.pipeline_name,
              nodes: nodesPayload,
              edges: edgesPayload
            })
          });

          if (response.ok) {
            executionResult = await response.json();
            break; 
          }
          console.warn(`Airflow asimilando el DAG (Intento ${i + 1}/6)...`);
        } catch (e) {
          console.warn(`Esperando a la red (Intento ${i + 1}/6)...`);
        }
        await new Promise(resolve => setTimeout(resolve, 5000));
      }

      if (!executionResult) throw new Error("Airflow no respondió tras 30 segundos.");

      simulation.value.execution_id = executionResult.execution_id;
      simulation.value.status = 'Running'; 
      if (simulation.value.metadata) simulation.value.metadata.updated_at = new Date().toISOString();

      syncDatabase(); 
      await loadExecutionData(simulation.value.execution_id);
      startPolling();

    } catch (error) {
      console.error('Error al iniciar la ejecución:', error);
      alert('Airflow aún no está listo para ejecutar esta simulación. Por favor, reintenta en unos segundos.');
    }
  }
};
*/
const handlePlay = async () => {
  if (!simulation.value) return;

  // CASO 1: si la ejecución está pausada, Play actúa como Resume.
  // No crea una ejecución nueva. Solo cambia control_state de Paused a Running en el backend.
  if (currentExecutionStatus.value === 'paused' && simulation.value.execution_id) {
    try {
      const response = await fetch(`${BACKEND_URL}/executions/${simulation.value.execution_id}/resume`, {
        method: 'POST'
      });

      if (!response.ok) {
        throw new Error(`Resume failed: ${response.status}`);
      }

      simulation.value.status = 'Running';

      if (simulation.value.metadata) {
        simulation.value.metadata.updated_at = new Date().toISOString();
      }

      syncDatabase();
      await loadExecutionData(simulation.value.execution_id);
      startPolling();

    } catch (error) {
      console.error('Error resuming execution:', error);
      alert('No se pudo reanudar la ejecución.');
    }

    return;
  }

  // CASO 2: si está Ready, crea una ejecución nueva como ya hacía antes.
  if (canPlay.value) {
    try {
      /*const nodesPayload = actualPipelineNodes.value.map((node: any) => ({
        id: String(node.instanceId || node.id || node.node_id),
        modelId: node.id || node.node_type || node.modelId
      }));
      */
      const nodesPayload = actualPipelineNodes.value.map((node: any) => ({
        id: String(node.instanceId || node.id || node.node_id),
        modelId: node.id || node.node_type || node.modelId,
        node_parameters: node.parameters || node.node_parameters || {},
        execution_input: node.executionInput || node.execution_input || {}
      }));

      const rawEdges = pipeline.value?.pipeline_connections || pipeline.value?.edges || [];
      const edgesPayload = rawEdges.map((conn: any) => ({
        source: String(conn.source || conn.source_node_id),
        target: String(conn.target || conn.target_node_id)
      }));

      // BUCLE ANTI-404 MÁGICO
      let executionResult = null;
      for (let i = 0; i < 6; i++) {
        try {
          const response = await fetch(`${BACKEND_URL}/executions`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              pipelineName: simulation.value.pipeline_id || simulation.value.pipeline_name,
              nodes: nodesPayload,
              edges: edgesPayload
            })
          });

          if (response.ok) {
            executionResult = await response.json();
            break;
          }

          console.warn(`Airflow asimilando el DAG (Intento ${i + 1}/6)...`);
        } catch (e) {
          console.warn(`Esperando a la red (Intento ${i + 1}/6)...`);
        }

        await new Promise(resolve => setTimeout(resolve, 5000));
      }

      if (!executionResult) {
        throw new Error("Airflow no respondió tras 30 segundos.");
      }

      simulation.value.execution_id = executionResult.execution_id;
      simulation.value.status = 'Running';

      if (simulation.value.metadata) {
        simulation.value.metadata.updated_at = new Date().toISOString();
      }

      syncDatabase();
      await loadExecutionData(simulation.value.execution_id);
      startPolling();

    } catch (error) {
      console.error('Error al iniciar la ejecución:', error);
      alert('Airflow aún no está listo para ejecutar esta simulación. Por favor, reintenta en unos segundos.');
    }
  }
};

//const handlePause = () => { if (canPause.value) { simulation.value.status = 'Paused'; syncDatabase(); } };
const handlePause = async () => {
  if (!canPause.value || !simulation.value?.execution_id) return;

  try {
    const response = await fetch(`${BACKEND_URL}/executions/${simulation.value.execution_id}/pause`, {
      method: 'POST'
    });

    if (!response.ok) {
      throw new Error(`Pause failed: ${response.status}`);
    }

    simulation.value.status = 'Paused';

    if (simulation.value.metadata) {
      simulation.value.metadata.updated_at = new Date().toISOString();
    }

    syncDatabase();
    await loadExecutionData(simulation.value.execution_id);

  } catch (error) {
    console.error('Error pausing execution:', error);
    alert('No se pudo pausar la ejecución.');
  }
};



//const handleStop = () => { if (canStop.value) { simulation.value.status = 'Aborted'; syncDatabase(); } };
const handleStop = async () => {
  if (!canStop.value || !simulation.value?.execution_id) return;

  const isConfirmed = confirm('Are you sure you want to stop this execution?');
  if (!isConfirmed) return;

  try {
    const response = await fetch(`${BACKEND_URL}/executions/${simulation.value.execution_id}/stop`, {
      method: 'POST'
    });

    if (!response.ok) {
      throw new Error(`Stop failed: ${response.status}`);
    }

    simulation.value.status = 'Aborted';

    if (simulation.value.metadata) {
      simulation.value.metadata.updated_at = new Date().toISOString();
    }

    syncDatabase();
    await loadExecutionData(simulation.value.execution_id);
    stopPolling();

  } catch (error) {
    console.error('Error stopping execution:', error);
    alert('No se pudo detener la ejecución.');
  }
};




/*const handleRestart = () => { 
  if (canRestart.value) { 
    simulation.value.status = 'Running'; 
    if (simulation.value.metadata) simulation.value.metadata.updated_at = new Date().toISOString();
    syncDatabase(); 
  } 
};
*/
const handleRestart = async () => {
  if (!canRestart.value || !simulation.value) return;

  const isConfirmed = confirm('Are you sure you want to restart this execution?');
  if (!isConfirmed) return;

  try {
    /*const nodesPayload = actualPipelineNodes.value.map((node: any) => ({
      id: String(node.instanceId || node.id || node.node_id),
      modelId: node.id || node.node_type || node.modelId
    }));
    */
   const nodesPayload = actualPipelineNodes.value.map((node: any) => ({
      id: String(node.instanceId || node.id || node.node_id),
      modelId: node.id || node.node_type || node.modelId,
      node_parameters: node.parameters || node.node_parameters || {},
      execution_input: node.executionInput || node.execution_input || {}
    }));
    const rawEdges = pipeline.value?.pipeline_connections || pipeline.value?.edges || [];
    const edgesPayload = rawEdges.map((conn: any) => ({
      source: String(conn.source || conn.source_node_id),
      target: String(conn.target || conn.target_node_id)
    }));

    let executionResult = null;

    for (let i = 0; i < 6; i++) {
      try {
        const response = await fetch(`${BACKEND_URL}/executions`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            pipelineName: simulation.value.pipeline_id || simulation.value.pipeline_name,
            nodes: nodesPayload,
            edges: edgesPayload
          })
        });

        if (response.ok) {
          executionResult = await response.json();
          break;
        }

        console.warn(`Airflow asimilando el DAG para restart (Intento ${i + 1}/6)...`);
      } catch (e) {
        console.warn(`Esperando a la red para restart (Intento ${i + 1}/6)...`);
      }

      await new Promise(resolve => setTimeout(resolve, 5000));
    }

    if (!executionResult) {
      throw new Error('Airflow no respondió tras 30 segundos.');
    }

    simulation.value.execution_id = executionResult.execution_id;
    simulation.value.status = 'Running';

    selectedTaskId.value = null;
    executionLogs.value = [];

    if (simulation.value.metadata) {
      simulation.value.metadata.updated_at = new Date().toISOString();
    }

    syncDatabase();
    await loadExecutionData(simulation.value.execution_id);
    startPolling();

  } catch (error) {
    console.error('Error restarting execution:', error);
    alert('No se pudo reiniciar la ejecución.');
  }
};



const handleDelete = () => {
  if (canDelete.value) {
    if (confirm(`Are you sure you want to delete ${simulationId}?`)) {
      let sims = JSON.parse(localStorage.getItem('simulations_db') || '[]');
      sims = sims.filter((s: any) => s.simulation_id !== simulationId);
      localStorage.setItem('simulations_db', JSON.stringify(sims));
      router.push('/execution/simulations');
    }
  }
};

const executionStepStatusMap = computed(() => {
  const statusMap: Record<string, string> = {};
  if (!executionData.value?.steps) return statusMap;
  executionData.value.steps.forEach((step: any) => {
    if (step.task_id) statusMap[step.task_id] = step.state;
  });
  return statusMap;
});

const isEngagePipeline = computed(() => {
  const pId =
    simulation.value?.pipeline_id ||
    simulation.value?.pipeline_name ||
    pipeline.value?.pipeline_id ||
    pipeline.value?.name ||
    '';

  return pId === 'PIPE-ENGAGE-001' || pId === 'PIPE-CASO2';
});

const getExecutionStepByModel = (modelId: string) => {
  return executionData.value?.steps?.find((step: any) => step.modelId === modelId) || null;
};

const translatorStep = computed(() => getExecutionStepByModel('m23'));
const mapperStep = computed(() => getExecutionStepByModel('m24'));

const translatorExecutionInput = computed(() => {
  return translatorStep.value?.execution_input || {};
});

const translatorResult = computed(() => {
  return translatorStep.value?.result || null;
});

const mapperResult = computed(() => {
  return mapperStep.value?.result || null;
});

const normalizedAlerts = computed(() => {
  return translatorResult.value?.output?.["Normalized alerts"] || [];
});

const normalizedAlertsCount = computed(() => {
  return (
    translatorResult.value?.output?.["Number of normalized alerts"] ??
    normalizedAlerts.value.length ??
    0
  );
});

const engageRecommendation = computed(() => {
  return mapperResult.value?.output?.["MITRE Engage recommendation"] || null;
});

const prettyJson = (value: any) => {
  try {
    return JSON.stringify(value ?? {}, null, 2);
  } catch {
    return '{}';
  }
};


const getNodeStatusClass = (node: any) => {
  if (!node) return '';
  const expectedTaskId = buildExpectedTaskId(node);
  const status = executionStepStatusMap.value[expectedTaskId];
  if (!status) return '';
  const s = status.toLowerCase();
  if (s === 'success' || s === 'finished') return 'success';
  if (s === 'running') return 'running';
  if (s === 'failed' || s === 'error') return 'failed';
  if (s === 'queued' || s === 'ready') return 'ready';
  return '';
};

const showSearch = ref(false);
const canvasSearchQuery = ref('');
const zoomLevel = ref(1);
const canvasPanelRef = ref<HTMLElement | null>(null);

const handleHelpAlert = () => alert('Este lienzo muestra la ejecución en tiempo real de tu pipeline. Pulsa en un nodo para ver sus logs a la derecha.');
const zoomIn = () => { if (zoomLevel.value < 2) zoomLevel.value += 0.1; };
const zoomOut = () => { if (zoomLevel.value > 0.4) zoomLevel.value -= 0.1; };
const toggleFullscreen = () => {
  if (!document.fullscreenElement) canvasPanelRef.value?.requestFullscreen().catch(() => {});
  else document.exitFullscreen();
};

const aggregatedData = computed(() => {
  const data = { inputs: [] as string[], outputs: [] as string[], params: [] as string[] };
  if (actualPipelineNodes.value.length === 0) return data;
  actualPipelineNodes.value.forEach((node: any) => {
    if (node.inputs) data.inputs.push(...node.inputs);
    if (node.outputs) data.outputs.push(...node.outputs);
    if (node.parameters || node.node_parameters) data.params.push(...Object.keys(node.parameters || node.node_parameters));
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
     <h2 class="text-2xl font-bold text-slate-800">
        <span class="text-sky-700" style="color: #0369a1;">
          {{ executionData?.pipeline_name || simulation?.pipeline_name || pipeline?.pipeline_id || 'Unknown Pipeline' }}
        </span>
        <span class="mx-2" style="color: #94a3b8; margin-left: 8px; margin-right: 8px;">/</span>
        
        <span>{{ simulationId }}</span>
        
        <span class="text-gray fw-normal" style="font-size: 1rem; color: #64748b; font-weight: normal; margin-left: 8px;">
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
        <button class="btn-action" @click="$router.push(`/execution/simulations/${simulationId}/results`)">
          Results
        </button>
      </div>
    </div>

    <div class="main-grid">
      <div class="left-col">
        
        <div class="panel canvas-panel" ref="canvasPanelRef">
          <h3>Mission Analysis Pipeline</h3>
          
          <div class="canvas-controls">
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

          <div class="mock-canvas" v-if="actualPipelineNodes.length > 0" style="overflow: auto;">
            <!-- WRAPPER DINÁMICO DE ZOOM -->
            <div :style="{ transform: `scale(${zoomLevel})`, transformOrigin: 'top left', transition: 'transform 0.2s ease', minHeight: '100%', display: 'flex', alignItems: 'center' }">
              
              <div class="node-circle start"></div>
              
              <template v-for="(node, index) in actualPipelineNodes" :key="node.instanceId || node.id || index">
                <div class="line"></div>
                <div 
                  class="node-box" 
                  :class="[getNodeStatusClass(node), { 'selected-node': selectedTaskId === buildExpectedTaskId(node) }]"
                  @click="selectNodeAndLoadLogs(node)"
                >
                  {{ node.name || node.node_name || node.modelId || 'Unknown Node' }}
                </div>
              </template>
              
            </div>
          </div>
          
          <div class="mock-canvas" v-else>
            <p style="color: #64748B; font-size: 13px;">No pipeline data available...</p>
          </div>
        </div>


        <!-- STEPS + ENGAGE -->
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

          <div v-if="isEngagePipeline" class="panel engage-results-panel">
              <h3>Execution Results</h3>

              <div class="engage-results-grid">
                <div class="data-group engage-results-group">
                  <label>Execution Input</label>

                  <div class="engage-card">
                    <div class="engage-row">
                      <strong>Imported file:</strong>
                      <span>{{ translatorExecutionInput.alert_file_name || 'No file imported' }}</span>
                    </div>

                    <div class="engage-json-block">
                      <div class="engage-json-title">Raw SIEM Alert</div>
                      <pre>{{ prettyJson(translatorExecutionInput.alert_json || {}) }}</pre>
                    </div>
                  </div>
                </div>

                <div class="data-group engage-results-group">
                  <label>Translator Output</label>

                  <div class="engage-card">
                    <div class="engage-row">
                      <strong>Normalized alerts:</strong>
                      <span>{{ normalizedAlertsCount }}</span>
                    </div>

                    <div v-if="normalizedAlerts.length > 0" class="engage-table-wrapper">
                      <table class="engage-table">
                        <thead>
                          <tr>
                            <th>ID</th>
                            <th>Name</th>
                            <th>Description</th>
                            <th>TTPs</th>
                            <th>Alert Type</th>
                          </tr>
                        </thead>
                        <tbody>
                          <tr v-for="(alert, index) in normalizedAlerts" :key="alert.id || index">
                            <td>{{ alert.id }}</td>
                            <td>{{ alert.name }}</td>
                            <td>{{ alert.description }}</td>
                            <td>
                              <span v-if="Array.isArray(alert.ttps)">
                                {{ alert.ttps.join(', ') }}
                              </span>
                              <span v-else>
                                {{ alert.ttps }}
                              </span>
                            </td>
                            <td>{{ alert.alert_type }}</td>
                          </tr>
                        </tbody>
                      </table>
                    </div>

                    <div v-else class="engage-empty">
                      No normalized alerts available yet.
                    </div>

                    <div class="engage-json-block">
                      <div class="engage-json-title">Translator raw output</div>
                      <pre>{{ prettyJson(translatorResult?.output || {}) }}</pre>
                    </div>
                  </div>
                </div>

                <div class="data-group engage-results-group">
                  <label>Engage Mapper Output</label>

                  <div class="engage-card">
                    <div v-if="engageRecommendation" class="engage-json-block">
                      <div class="engage-json-title">MITRE Engage recommendation</div>
                      <pre>{{ prettyJson(engageRecommendation) }}</pre>
                    </div>

                    <div v-else class="engage-empty">
                      No Engage recommendation available yet.
                    </div>

                    <div class="engage-json-block">
                      <div class="engage-json-title">Mapper raw output</div>
                      <pre>{{ prettyJson(mapperResult?.output || {}) }}</pre>
                    </div>
                  </div>
                </div>
              </div>
            </div>

        </div>
      </div>




      <div class="right-col panel">
        <h3>Simulation Overview</h3>
        
        <div class="data-group">
          <label>Execution Status</label>
          <div>
            <span class="status-badge" :class="displayExecutionStatus.toLowerCase()">
                 {{ displayExecutionStatus }}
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

        
        <div class="data-group logs-group">
          <label>Execution Logs</label>
          <div class="logs-container">
            <div v-if="logsLoading" class="log-loading">Loading logs...</div>
            <template v-else-if="executionLogs.length > 0">
              <div v-for="(line, index) in executionLogs" :key="index" class="log-line">
                <template v-if="typeof line === 'string'">
                  {{ line }}
                </template>
                <template v-else>
                  <span class="log-time">{{ line.timestamp ? line.timestamp + ' ' : '' }}</span>{{ line.event || JSON.stringify(line) }}
                </template>
              </div>
            </template>
            <div v-else class="log-empty">No logs available for this task. Select a node to view logs.</div>
          </div>
        </div>

      </div>
    </div>
  </div>
</template>

<style scoped src="./DetailedViewExecutor.css"></style>

<style scoped>
/* SOBREESCRITURAS DE CSS Y MEJORAS DE DISEÑO */

/* Estado "Finished" (Verde fuerte con texto blanco) */
/*.status-badge.finished {
  background-color: #5A9D22 !important;
  color: #FFFFFF !important;
}
*/
/* Estado "Success" */
.status-badge.success {
  background-color: #5A9D22 !important;
  color: #FFFFFF !important;
}

.status-badge.ready {
  background-color: #A855F7 !important; /* Morado fuerte */
  color: #FFFFFF !important; /* Letra blanca */
  border: 1px solid #9333EA !important;
}

/* Colores dinámicos para los Nodos del Pipeline según Airflow */
.node-box.success, .step-badge.success {
  background-color: #D1FAE5 !important;
  color: #065F46 !important;
  border: 1px solid #10B981 !important;
  transition: all 0.3s ease;
}

.node-box.ready, .step-badge.ready {
  background-color: #F3E8FF !important; /* Morado clarito para las cajas */
  color: #6B21A8 !important; /* Texto morado oscuro */
  border: 1px solid #A855F7 !important;
  transition: all 0.3s ease;
}

.node-box.running, .step-badge.running {
  background-color: #E0F2FE !important;
  color: #0369A1 !important;
  border: 1px solid #0EA5E9 !important;
  box-shadow: 0 0 8px rgba(14, 165, 233, 0.4);
  animation: pulse-blue 2s infinite;
}

@keyframes pulse-blue {
  0% { box-shadow: 0 0 0 0 rgba(14, 165, 233, 0.4); }
  70% { box-shadow: 0 0 0 6px rgba(14, 165, 233, 0); }
  100% { box-shadow: 0 0 0 0 rgba(14, 165, 233, 0); }
}

/* Caja de Logs mejorada (Pequeña y con Scroll) */
.logs-container {
  max-height: 220px; /* Limita la altura */
  overflow-y: auto;  /* Añade la barra deslizable vertical */
  background-color: #F8FAFB;
  border: 1px solid #E2E8F0;
  border-radius: 6px;
  padding: 12px;
  font-family: 'Fira Code', monospace, sans-serif;
  font-size: 11px;
  color: #334155;
  line-height: 1.5;
}

/* Scrollbar personalizada para la caja de Logs */
.logs-container::-webkit-scrollbar {
  width: 6px;
}
.logs-container::-webkit-scrollbar-track {
  background: #F1F5F9;
  border-radius: 4px;
}
.logs-container::-webkit-scrollbar-thumb {
  background-color: #CBD5E1;
  border-radius: 4px;
}
.logs-container::-webkit-scrollbar-thumb:hover {
  background-color: #94A3B8;
}

/* Detalles de las líneas de log */
.log-line {
  margin-bottom: 4px;
  border-bottom: 1px dashed #E2E8F0;
  padding-bottom: 2px;
}
.log-line:last-child {
  border-bottom: none;
}
.log-time {
  color: #94A3B8;
  margin-right: 8px;
}
.log-loading, .log-empty {
  color: #64748B;
  font-style: italic;
  text-align: center;
  margin-top: 20px;
}
</style>