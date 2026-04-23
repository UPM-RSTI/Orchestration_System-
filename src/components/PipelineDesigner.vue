<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue';
import { useRouter, useRoute } from 'vue-router';
import pipelinesData from '../assets/pipelines.json';

const router = useRouter();
const route = useRoute();

// Simulamos que el usuario ha hecho cambios
const isDirty = ref(false); 

// El nombre o ID actual de la pipeline
const pipelineId = ref('PIPE-NEW-001');
const pipelineStatus = ref('planned');

// --- ESTADO PARA EL TOAST DE ÉXITO ---
const showToast = ref(false);
const toastPipelineId = ref('');
const toastAction = ref('');


// --- CONSTANTE DE MODELOS RESTAURADA CON TODOS TUS DETALLES ---
/*
const availableModels = ref([
  // --- MODELOS ORIGINALES (Mantenidos) ---
  { 
    id: 'm1', name: 'Cyber ISR', desc: 'Normalize sensor/telemetry and intelligence feeds.',
    inputs: ['Sensor nodes', 'Network telemetry'], outputs: ['Intel signal score'],
    intermediate: ['Cross correlation', 'Confidence min'],
    compatibleInputs: [], compatibleOutputs: ['m2'],
    parameters: { use_external_feeds: 1, feed_confidence_multiplier: 1.1, confidence_minimum: 0.55 },
    execution: { mode: 'Single Run', duration: 1, intervention: 'Fully Automated' },
    outputConfig: { variables: 'n_detected_anomalies, intel_signal_score', visualization: 'Timeline, Heatmap' }
  },
  { 
    id: 'm2', name: 'Threat Generation', desc: 'Produce candidate threat scenarios (attackers, TTPs).',
    inputs: ['Intel signal score'], outputs: ['Threat Likelihood vectors'],
    intermediate: ['Adversary profiles', 'Complexity factor'],
    compatibleInputs: ['m1'], compatibleOutputs: ['m3', 'm8'],
    parameters: { max_attack_steps: 5, complexity_factor: 4 },
    execution: { mode: 'Monte Carlo', duration: 1, intervention: 'Full Human Supervision' },
    outputConfig: { variables: 'threat_vector_score, scenario_probability_pct', visualization: 'Heatmap, Timeline, Graph' }
  },
  { 
    id: 'm3', name: 'Risk Assessment', desc: 'Compute probability, impact, MoS decrement per mission objective.',
    inputs: ['Threat Likelihood vectors'], outputs: ['Risk score'],
    intermediate: ['CIA weights', 'CVSS means'],
    compatibleInputs: ['m2', 'm11'], compatibleOutputs: ['m4'],
    jsonFormat: '{\n  "threat_id": "T001",\n  "threat_name": "Phishing Attack",\n  "threat_category": "Social Engineering"\n}',
    parameters: { Confidentiality: 0.1, Integrity: 0.1, Availability: 0.1, Priority: 0.1, Status: 0.1 },
    execution: { mode: 'Single Run', duration: 1, intervention: 'Fully Automated' },
    outputConfig: { variables: 'Risk Score, Mission degradation%', visualization: 'Heatmap, Timeline, Graph' }
  },
  { 
    id: 'm4', name: 'Exposure/Propagation Simulation', desc: 'Simulate lateral movement and mission propagation, compute cumulative mission impact (ΔMoS) per objective.',
    inputs: ['Risk score'], outputs: ['Exposure score'],
    intermediate: ['Propagation depth', 'Uncertainty analysis'],
    compatibleInputs: ['m3'], compatibleOutputs: ['m5', 'm7'],
    parameters: { max_propagation_depth: 6, result_aggregation_mode: 1 },
    execution: { mode: 'Monte Carlo', duration: 2, intervention: 'Semi Automated' },
    outputConfig: { variables: 'mission_degradation_pct, exposure_score', visualization: 'Heatmap, Timeline' }
  },
  { id: 'm5', name: 'Countermeasure Planner (Proactive)', desc: 'Evaluate mitigation alternatives, cost/effectiveness.', inputs: ['Exposure score'], outputs: ['Mitigation Score'], intermediate: [], compatibleInputs: ['m4'], compatibleOutputs: ['m6'], parameters: { Effectiveness: 0.8 }, execution: { mode: 'Single Run', duration: 1, intervention: 'Fully Automated' }, outputConfig: { variables: 'Mitigation Score', visualization: 'Graph' } },
  { id: 'm6', name: 'Countermeasure Executor (Reactive)', desc: 'Generate recommended reactive actions (isolation, blacklists).', inputs: ['Mitigation Score'], outputs: ['Actions Applied'], intermediate: [], compatibleInputs: ['m5'], compatibleOutputs: ['m9'], parameters: { Isolation_Level: 0.9 }, execution: { mode: 'Single Run', duration: 1, intervention: 'Fully Automated' }, outputConfig: { variables: 'Actions Applied', visualization: 'Timeline' } },
  { id: 'm7', name: 'Trade-off Optimizer', desc: 'Select countermeasure subset to maximize MoS subject to constraints (time, resources).', inputs: ['Exposure score'], outputs: ['Optimization Metric'], intermediate: [], compatibleInputs: ['m4'], compatibleOutputs: ['m9'], parameters: { Cost_Weight: 0.5, Time_Weight: 0.5 }, execution: { mode: 'Monte Carlo', duration: 3, intervention: 'Fully Automated' }, outputConfig: { variables: 'Optimization Metric', visualization: 'Heatmap' } },
  { id: 'm8', name: 'Visualization/ATT&CK Mapper', desc: 'Map detected TTPs to MITRE and produce heatmaps.', inputs: ['Threat Likelihood vectors'], outputs: ['TTP Coverage'], intermediate: [], compatibleInputs: ['m2'], compatibleOutputs: ['m9'], parameters: { Map_Depth: 1.0 }, execution: { mode: 'Single Run', duration: 1, intervention: 'Fully Automated' }, outputConfig: { variables: 'TTP Coverage', visualization: 'Heatmap' } },
  { id: 'm9', name: 'Metrics Aggregator & Scorecard', desc: 'Compile objective scores and mission success probability.', inputs: ['Actions Applied', 'Optimization Metric', 'TTP Coverage'], outputs: ['Overall Score'], intermediate: [], compatibleInputs: ['m6', 'm7', 'm8'], compatibleOutputs: [], parameters: { Aggregation_Weight: 1.0 }, execution: { mode: 'Single Run', duration: 1, intervention: 'Fully Automated' }, outputConfig: { variables: 'Overall Score', visualization: 'Graph' } },

  // --- NUEVOS MODELOS INTEGADOS ---
  { 
    id: 'm10', name: 'Potential Risk Calculation', desc: 'Analítico predictivo. Calcula riesgo hipotético basado en un CKT alternativo y parámetros what-if.',
    inputs: ['CKT Alternative', 'What-if parameters'], outputs: ['Hypothetical Risk', 'Risk Trends'],
    intermediate: ['Trend variance'], compatibleInputs: ['m14', 'm15'], compatibleOutputs: ['m18'],
    parameters: { projection_days: 30, confidence_interval: 0.95 },
    execution: { mode: 'Monte Carlo', duration: 2, intervention: 'Semi Automated' },
    outputConfig: { variables: 'hypothetical_risk_score, trend_slope', visualization: 'Graph, Timeline' }
  },
  { 
    id: 'm11', name: 'CKT Determination', desc: 'Priorización de activos y servicios críticos basándose en el CKT base y contexto misional.',
    inputs: ['CKT Baseline', 'Mission Context'], outputs: ['Prioritized Assets'],
    intermediate: ['Centrality score'], compatibleInputs: ['m13'], compatibleOutputs: ['m3', 'm2'],
    parameters: { criticality_threshold: 0.8 },
    execution: { mode: 'Single Run', duration: 1, intervention: 'Fully Automated' },
    outputConfig: { variables: 'asset_rank, criticality_index', visualization: 'Graph, Table' }
  },
  { 
    id: 'm12', name: 'Pipeline Execution Control', desc: 'Orquestación maestra. Controla la ejecución de DAGs sobre diferentes CKTs.',
    inputs: ['Pipeline DAG', 'CKTs'], outputs: ['Execution Traces'],
    intermediate: ['State locks'], compatibleInputs: ['m16'], compatibleOutputs: ['m17'],
    parameters: { max_concurrent_nodes: 5 },
    execution: { mode: 'Single Run', duration: 1, intervention: 'Fully Automated' },
    outputConfig: { variables: 'execution_status, node_latency', visualization: 'Timeline' }
  },
  { 
    id: 'm13', name: 'CKT Characterisation - Baseline', desc: 'Genera el modelo estructural base versionado a partir de la arquitectura y activos.',
    inputs: ['Architecture specs', 'Asset list'], outputs: ['CKT Baseline'],
    intermediate: ['Topology graph'], compatibleInputs: [], compatibleOutputs: ['m11', 'm14'],
    parameters: { version_tag: '1.0' },
    execution: { mode: 'Single Run', duration: 1, intervention: 'Semi Automated' },
    outputConfig: { variables: 'node_count, edge_count', visualization: 'Graph' }
  },
  { 
    id: 'm14', name: 'CKT Characterisation - Alternative', desc: 'Construye un CKT alternativo aplicando modificaciones al Baseline.',
    inputs: ['CKT Baseline', 'Modifications'], outputs: ['CKT Alternative'],
    intermediate: ['Delta diffs'], compatibleInputs: ['m13'], compatibleOutputs: ['m10', 'm18'],
    parameters: { apply_strict_validation: true },
    execution: { mode: 'Single Run', duration: 1, intervention: 'Fully Automated' },
    outputConfig: { variables: 'modified_nodes_count', visualization: 'Graph' }
  },
  { 
    id: 'm15', name: 'CKT Characterisation - Excursions', desc: 'Exploración What-if: Inyecta cambios hipotéticos en masa a la arquitectura.',
    inputs: ['CKT Alternative', 'Hypothesis rules'], outputs: ['CKT Excursion'],
    intermediate: ['Rule validations'], compatibleInputs: ['m14'], compatibleOutputs: ['m10', 'm18'],
    parameters: { excursion_depth: 3 },
    execution: { mode: 'Monte Carlo', duration: 2, intervention: 'Semi Automated' },
    outputConfig: { variables: 'excursion_variance', visualization: 'Heatmap' }
  },
  { 
    id: 'm16', name: 'Analytical Pipeline (DAG) Builder', desc: 'Modelo estructural de ejecución. Transforma dependencias de modelos en un Pipeline DAG ejecutable.',
    inputs: ['Models list', 'Dependencies'], outputs: ['Pipeline DAG'],
    intermediate: ['Topological sort'], compatibleInputs: [], compatibleOutputs: ['m12'],
    parameters: { allow_cycles: false },
    execution: { mode: 'Single Run', duration: 1, intervention: 'Fully Automated' },
    outputConfig: { variables: 'dag_depth, validation_status', visualization: 'Graph' }
  },
  { 
    id: 'm17', name: 'Pipeline Execution State', desc: 'Monitoriza eventos de ejecución y gestiona estados (CREATED, RUNNING, etc).',
    inputs: ['Execution Traces'], outputs: ['Current State'],
    intermediate: ['Event queue'], compatibleInputs: ['m12'], compatibleOutputs: ['m22'],
    parameters: { poll_interval_ms: 1000 },
    execution: { mode: 'Single Run', duration: 1, intervention: 'Fully Automated' },
    outputConfig: { variables: 'status_label, progress_pct', visualization: 'Timeline' }
  },
  { 
    id: 'm18', name: 'Scenario Comparison', desc: 'Compara múltiples CKTs y resultados de escenarios generando heatmaps de diferencias.',
    inputs: ['Hypothetical Risk', 'CKT Excursion'], outputs: ['Scenario Comparatives'],
    intermediate: ['Distance matrix'], compatibleInputs: ['m10', 'm15'], compatibleOutputs: ['m22'],
    parameters: { comparison_metric: 'risk_delta' },
    execution: { mode: 'Single Run', duration: 2, intervention: 'Fully Automated' },
    outputConfig: { variables: 'max_divergence, mean_delta', visualization: 'Heatmap' }
  },
  { 
    id: 'm19', name: 'Reporting', desc: 'Consolida metadatos y resultados analíticos en informes estructurados finales.',
    inputs: ['Overall Score', 'Scenario Comparatives'], outputs: ['Structured Report'],
    intermediate: ['Report templates'], compatibleInputs: ['m9', 'm18'], compatibleOutputs: [],
    parameters: { format: 'PDF', include_raw_data: false },
    execution: { mode: 'Single Run', duration: 1, intervention: 'Fully Automated' },
    outputConfig: { variables: 'report_url, generation_time', visualization: 'Table' }
  },
  { 
    id: 'm20', name: 'Opportunity Discovery', desc: 'Descubre Cyber Opportunities evaluando CKT, vectores e hipótesis.',
    inputs: ['CKT Alternative', 'Threat Likelihood vectors'], outputs: ['Cyber Opportunities'],
    intermediate: ['Vulnerability clusters'], compatibleInputs: ['m14', 'm2'], compatibleOutputs: ['m21'],
    parameters: { discovery_heuristic: 'aggressive' },
    execution: { mode: 'Monte Carlo', duration: 2, intervention: 'Fully Automated' },
    outputConfig: { variables: 'opportunities_found_count', visualization: 'Graph' }
  },
  { 
    id: 'm21', name: 'Opportunity Assessment', desc: 'Evalúa oportunidades según utilidad, coste, riesgo y viabilidad.',
    inputs: ['Cyber Opportunities'], outputs: ['Opportunity Assessment Score'],
    intermediate: ['Utility weights'], compatibleInputs: ['m20'], compatibleOutputs: ['m22'],
    parameters: { utility_weight: 0.4, risk_tolerance: 0.5 },
    execution: { mode: 'Single Run', duration: 1, intervention: 'Semi Automated' },
    outputConfig: { variables: 'feasibility_index, net_utility', visualization: 'Heatmap' }
  },
  { 
    id: 'm22', name: 'Opportunity Window Identification', desc: 'Identifica ventanas temporales óptimas para actuar según el assessment.',
    inputs: ['Opportunity Assessment Score', 'Current State'], outputs: ['Optimal Time Windows'],
    intermediate: ['Time series forecast'], compatibleInputs: ['m21', 'm17'], compatibleOutputs: [],
    parameters: { min_window_duration_hrs: 2 },
    execution: { mode: 'Single Run', duration: 1, intervention: 'Fully Automated' },
    outputConfig: { variables: 'window_start, window_end', visualization: 'Timeline' }
  }
]);
*/

//NUEVO Mario 22/04
///////////
const BACKEND_URL = 'http://labserver05.lab.dit.upm.es:5667';
const availableModels = ref<any[]>([]);
  const loadModels = async () => {
  try {
    const response = await fetch(`${BACKEND_URL}/models`);

    if (!response.ok) {
      throw new Error(`Error loading models: ${response.status}`);
    }

    const data = await response.json();
    availableModels.value = data;
  } catch (error) {
    console.error('Error loading models from backend:', error);
  }
};

//////

const canvasNodes = ref<any[]>([]);
const connections = ref<{ id: string, source: number, target: number }[]>([]);
const isConnecting = ref(false);
const connectingSourceNode = ref<any | null>(null);
const tempLineX = ref(0);
const tempLineY = ref(0);
const NODE_WIDTH = 220; 

const selectedLibraryModel = ref<any | null>(null); 
const selectedCanvasNode = ref<any | null>(null);   

// --- SISTEMA DE MODALES PERSONALIZADOS ---
const showModal = ref(false);
const modalConfig = ref({
  title: '',
  message: '',
  buttonText: 'Continue',
  action: () => { showModal.value = false; }
});

const openModal = (config: any) => {
  modalConfig.value = { ...modalConfig.value, ...config };
  showModal.value = true;
};
const closeModal = () => { showModal.value = false; };

const selectLibraryModel = (model: any) => { selectedLibraryModel.value = model; selectedCanvasNode.value = null; };
const selectCanvasNode = (node: any) => { selectedCanvasNode.value = node; selectedLibraryModel.value = null; };

const formatParamLabel = (key: string) => {
  const formatted = key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
  return formatted.includes('Weight') || formatted.includes('Depth') || formatted.includes('Factor') || formatted.includes('Level') 
    ? formatted : `${formatted} Weight`;
};

// --- ALERTAS DE NAVEGACIÓN ---
const handleBackOrCancel = () => {
  if (isDirty.value) {
    openModal({
      title: 'Alert',
      message: 'Some changes have not been saved. Are you sure you want to leave without saving?',
      buttonText: 'Leave',
      action: () => {
        closeModal();
        router.push('/');
      }
    });
    return;
  }
  router.push('/');
};

// --- FUNCIÓN NATIVA PARA DESCARGAR JSON ---
const downloadJSON = (data: any, filename: string) => {
  const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
};

// --- EXPORTAR PIPELINE DESDE EL DISEÑADOR ---
const exportPipeline = () => {
  const performExport = () => {
    const pipelineData = {
      pipeline_id: pipelineId.value,
      pipeline_description: "Custom pipeline designed visually in the editor.",
      mission_characterization_id: "MC-SILENTNODE-2025-01",
      classification_level: "unclassified",
      pipeline_execution_mode: "deterministic",
      pipeline_status: pipelineStatus.value,
      results_summary: "Pending execution...",
      metadata: {
        tags: ["custom", route.params.id ? "edited" : "draft"], 
        notes: "",
        created_at: new Date().toISOString(), 
        updated_at: new Date().toISOString(),
        created_by: "current-user",
        last_validated_at: null
      },
      pipeline_input: {},
      pipeline_nodes: canvasNodes.value, 
      pipeline_connections: connections.value 
    };

    downloadJSON(pipelineData, `${pipelineId.value}.json`);
  };

  if (isDirty.value) {
    openModal({
      title: 'Alert',
      message: 'Some changes have not been saved. You need to save the changes before exporting a pipeline.',
      buttonText: 'Save',
      action: () => {
        savePipeline(false); 
        closeModal();        
        performExport();     
      }
    });
    return;
  }
  
  performExport();
};

const updatePipelineName = (event: Event) => {
  const target = event.target as HTMLElement;
  pipelineId.value = target.innerText.trim();
  isDirty.value = true;
};

const handleEnter = (event: KeyboardEvent) => { (event.target as HTMLElement).blur(); };

// --- CÁMARA Y LIENZO ---
const canvasRef = ref<HTMLElement | null>(null); 
const zoomLevel = ref(1); const panX = ref(0); const panY = ref(0); 
const showSearch = ref(false); const canvasSearchQuery = ref(''); 

const zoomIn = () => { zoomLevel.value = Math.min(zoomLevel.value + 0.1, 2); };
const zoomOut = () => { zoomLevel.value = Math.max(zoomLevel.value - 0.1, 0.4); };
const toggleFullscreen = () => { if (!document.fullscreenElement) canvasRef.value?.requestFullscreen().catch(e => console.error(e)); else document.exitFullscreen(); };
const isNodeDimmed = (nodeName: string) => { if (!canvasSearchQuery.value) return false; return !nodeName.toLowerCase().includes(canvasSearchQuery.value.toLowerCase()); };
const getCanvasCoords = (event: MouseEvent) => { const rect = canvasRef.value?.getBoundingClientRect(); if (!rect) return { x: 0, y: 0 }; return { x: (event.clientX - rect.left - panX.value) / zoomLevel.value, y: (event.clientY - rect.top - panY.value) / zoomLevel.value }; };

// --- CONEXIONES SVG (Con Alerta Modal) ---
const startConnection = (node: any, event: MouseEvent) => { connectingSourceNode.value = node; isConnecting.value = true; const coords = getCanvasCoords(event); tempLineX.value = coords.x; tempLineY.value = coords.y; };
const finishConnection = (targetNode: any) => {
  if (!isConnecting.value || !connectingSourceNode.value) return;
  if (targetNode.instanceId === connectingSourceNode.value.instanceId) { cancelConnection(); return; }

  const sourceOuts = connectingSourceNode.value.outputs || [];
  const targetIns = targetNode.inputs || [];

  if (sourceOuts.length > 0 && targetIns.length > 0) {
    const isCompatible = sourceOuts.some((out: string) => targetIns.includes(out));
    if (!isCompatible) {
      openModal({
        title: 'Error',
        message: `The connection between model <b>${connectingSourceNode.value.name}</b> and <b>${targetNode.name}</b> is incompatible`,
        buttonText: 'Continue',
        action: closeModal
      });
      cancelConnection();
      return;
    }
  }

  connections.value.push({ id: `conn-${Date.now()}`, source: connectingSourceNode.value.instanceId, target: targetNode.instanceId });
  isDirty.value = true; cancelConnection();
};

const cancelConnection = () => { isConnecting.value = false; connectingSourceNode.value = null; };
const calculatePath = (sourceId: number, targetId: number) => { const sourceNode = canvasNodes.value.find(n => n.instanceId === sourceId); const targetNode = canvasNodes.value.find(n => n.instanceId === targetId); if (!sourceNode || !targetNode) return ''; const startX = sourceNode.x + (NODE_WIDTH / 2); const startY = sourceNode.y; const endX = targetNode.x - (NODE_WIDTH / 2); const endY = targetNode.y; return `M ${startX} ${startY} C ${startX + 60} ${startY}, ${endX - 60} ${endY}, ${endX} ${endY}`; };
const calculateTempPath = () => { if (!connectingSourceNode.value) return ''; const startX = connectingSourceNode.value.x + (NODE_WIDTH / 2); const startY = connectingSourceNode.value.y; return `M ${startX} ${startY} C ${startX + 60} ${startY}, ${tempLineX.value - 60} ${tempLineY.value}, ${tempLineX.value} ${tempLineY.value}`; };

// --- DRAG & DROP Y PANNING ---
let activeDragNode: any = null; let offsetX = 0; let offsetY = 0; let isPanning = false; let startPanX = 0; let startPanY = 0; 
const onDragStart = (event: DragEvent, model: any) => { if (event.dataTransfer) { event.dataTransfer.setData('modelId', model.id); event.dataTransfer.effectAllowed = 'copy'; } };
const onDrop = (event: DragEvent) => {
  const modelId = event.dataTransfer?.getData('modelId');
  if (modelId) {
    const model = availableModels.value.find(m => m.id === modelId);
    if (model) {
      const coords = getCanvasCoords(event);
      const newNodeInstance = JSON.parse(JSON.stringify(model));
      newNodeInstance.instanceId = Date.now() + Math.random();
      newNodeInstance.x = coords.x;
      newNodeInstance.y = coords.y;

      canvasNodes.value.push(newNodeInstance);
      selectCanvasNode(newNodeInstance); 
      isDirty.value = true;
    }
  }
};

const onCanvasMouseDown = (event: MouseEvent) => { selectedLibraryModel.value = null; selectedCanvasNode.value = null; isPanning = true; startPanX = event.clientX - panX.value; startPanY = event.clientY - panY.value; };
const onNodeMouseDown = (node: any, event: MouseEvent) => { activeDragNode = node; selectCanvasNode(node); const coords = getCanvasCoords(event); offsetX = coords.x - node.x; offsetY = coords.y - node.y; };
const onCanvasMouseMove = (event: MouseEvent) => {
  const coords = getCanvasCoords(event);
  if (isConnecting.value) { tempLineX.value = coords.x; tempLineY.value = coords.y; } 
  else if (activeDragNode) { activeDragNode.x = coords.x - offsetX; activeDragNode.y = coords.y - offsetY; isDirty.value = true; } 
  else if (isPanning) { panX.value = event.clientX - startPanX; panY.value = event.clientY - startPanY; }
};
const onCanvasMouseUp = () => { activeDragNode = null; isPanning = false; if (isConnecting.value) cancelConnection(); };

const deleteSelectedNode = () => {
  if (selectedCanvasNode.value) {
    const idToDelete = selectedCanvasNode.value.instanceId;
    canvasNodes.value = canvasNodes.value.filter(node => node.instanceId !== idToDelete);
    connections.value = connections.value.filter(c => c.source !== idToDelete && c.target !== idToDelete);
    selectedCanvasNode.value = null; isDirty.value = true;
  }
};
const handleKeyDown = (event: KeyboardEvent) => { if (event.key === 'Delete' || event.key === 'Backspace') { if ((event.target as HTMLElement).tagName !== 'INPUT' && !(event.target as HTMLElement).isContentEditable) deleteSelectedNode(); } };

// --- INICIALIZACIÓN ---
onMounted(() => { 

// NUEVO Mario
  loadModels();
//

  window.addEventListener('keydown', handleKeyDown); 

  const routeId = route.params.id as string;
  if (routeId) {
    const savedData = localStorage.getItem('pipelines_db');
    const pipelines = savedData ? JSON.parse(savedData) : [];
    const existingPipeline = pipelines.find((p: any) => p.pipeline_id === routeId);
    
    if (existingPipeline) {
      pipelineId.value = existingPipeline.pipeline_id;
      canvasNodes.value = existingPipeline.pipeline_nodes || [];
      pipelineStatus.value = existingPipeline.pipeline_status || 'planned';
      connections.value = existingPipeline.pipeline_connections || [];
    } else {
      alert("Pipeline not found!");
      router.push('/');
    }
  } else {
    isDirty.value = true;
  }
});
onUnmounted(() => { window.removeEventListener('keydown', handleKeyDown); });
const handleHelpAlert = () => { window.alert('Preguntar para qué sirvo :)'); };



// MARIO 22/04/2026
//////////////////////////////////////////////////////////////////////////////////////////////

const buildPipelinePayload = () => {
  return {
    name: pipelineId.value,
    nodes: canvasNodes.value.map((node: any) => ({
      id: String(node.instanceId),
      modelId: node.id
    })),
    edges: connections.value.map((conn: any) => ({
      source: String(conn.source),
      target: String(conn.target)
    }))
  };
};

const validatePipelineWithBackend = async () => {
  try {
    const payload = buildPipelinePayload();

    const response = await fetch(`${BACKEND_URL}/pipelines`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });

    if (!response.ok) {
      throw new Error(`Pipeline validation failed: ${response.status}`);
    }

    return await response.json();
  } catch (error) {
    console.error('Error validating pipeline with backend:', error);
    throw error;
  }
};



const createExecutionInBackend = async () => {
  try {
    const payload = buildPipelinePayload();

    const response = await fetch(`${BACKEND_URL}/executions`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        pipelineName: pipelineId.value,
        nodes: payload.nodes,
        edges: payload.edges
      })
    });

    if (!response.ok) {
      throw new Error(`Execution creation failed: ${response.status}`);
    }

    return await response.json();
  } catch (error) {
    console.error('Error creating execution in backend:', error);
    throw error;
  }
};
///////////////////////////////////////////////////////////////////////////////////////


// VERSIÓN MARIO
const savePipeline = async (navigateBack = true) => {
  try {
    const validationResult = await validatePipelineWithBackend();

    if (!validationResult.valid) {
      openModal({
        title: 'Invalid pipeline',
        message: validationResult.errors.join('<br><br>'),
        buttonText: 'Continue',
        action: closeModal
      });
      return;
    }
  } catch (error) {
    openModal({
      title: 'Backend error',
      message: 'The pipeline could not be validated against the backend.',
      buttonText: 'Continue',
      action: closeModal
    });
    return;
  }

  const savedData = localStorage.getItem('pipelines_db');
  let currentPipelines = savedData ? JSON.parse(savedData) : [];

  // 1. VALIDACIÓN DE NOMBRES DUPLICADOS
  const isDuplicate = currentPipelines.some((p: any) => 
    p.pipeline_id.toLowerCase() === pipelineId.value.toLowerCase() && 
    p.pipeline_id !== route.params.id
  );

  if (isDuplicate) {
    openModal({
      title: 'Error',
      message: `A pipeline with the name <b>${pipelineId.value}</b> already exists. Please choose a different name.`,
      buttonText: 'Continue',
      action: closeModal
    });
    return;
  }


// --- GUARDAR PIPELINE (Con validación de duplicados y TOAST) ---
/*const savePipeline = (navigateBack = true) => {
  const savedData = localStorage.getItem('pipelines_db');
  let currentPipelines = savedData ? JSON.parse(savedData) : [];

  // 1. VALIDACIÓN DE NOMBRES DUPLICADOS
  const isDuplicate = currentPipelines.some((p: any) => 
    p.pipeline_id.toLowerCase() === pipelineId.value.toLowerCase() && 
    p.pipeline_id !== route.params.id
  );

  if (isDuplicate) {
    openModal({
      title: 'Error',
      message: `A pipeline with the name <b>${pipelineId.value}</b> already exists. Please choose a different name.`,
      buttonText: 'Continue',
      action: closeModal
    });
    return;
  }
*/
  // 2. CREACIÓN O ACTUALIZACIÓN
  const currentPipelineData = {
    pipeline_id: pipelineId.value,
    pipeline_description: "Custom pipeline designed visually in the editor.",
    mission_characterization_id: "MC-SILENTNODE-2025-01",
    classification_level: "unclassified",
    pipeline_execution_mode: "deterministic",
    pipeline_status: pipelineStatus.value,
    results_summary: "Pending execution...",
    metadata: {
      tags: ["custom", route.params.id ? "edited" : "draft"], 
      notes: "",
      created_at: new Date().toISOString(), 
      updated_at: new Date().toISOString(),
      created_by: "current-user",
      last_validated_at: null
    },
    pipeline_input: {},
    pipeline_nodes: canvasNodes.value, 
    pipeline_connections: connections.value 
  };

  if (route.params.id) {
    const index = currentPipelines.findIndex((p: any) => p.pipeline_id === route.params.id);
    if (index !== -1) {
      currentPipelineData.metadata.created_at = currentPipelines[index].metadata?.created_at || currentPipelineData.metadata.created_at;
      currentPipelines[index] = { ...currentPipelines[index], ...currentPipelineData };
    } else {
      currentPipelines.push(currentPipelineData);
    }
  } else {
    currentPipelines.push(currentPipelineData);
  }

  localStorage.setItem('pipelines_db', JSON.stringify(currentPipelines));
  isDirty.value = false;

  // Mostramos el Toast de Éxito
  toastPipelineId.value = pipelineId.value;
  toastAction.value = 'saved';
  showToast.value = true;
  setTimeout(() => { showToast.value = false; }, 3500);
  
  if (navigateBack) {
    router.push('/');
  }
};


/*
// --- EJECUTAR PIPELINE Y CREAR SIMULACIÓN ---
const runPipeline = async () => {
  // 1. Guardar estado del pipeline como tested
  pipelineStatus.value = 'tested';
  savePipeline(false); // Guardamos sin navegar

  // 2. Lógica para generar las iniciales
  const match = pipelineId.value.match(/^(.*?)(?:\s*(\(\d+\)))?$/);
  const baseName = match ? match[1].trim() : pipelineId.value.trim();
  const suffix = match && match[2] ? match[2] : '';
  
  const initials = baseName
    .split(/[\s_-]+/)
    .map(word => word.charAt(0))
    .filter(Boolean)
    .join('')
    .toUpperCase();

  const simPrefix = `SIM-${initials}${suffix}-`;

  // 3. Buscar en la "Base de Datos" de simulaciones para calcular el siguiente número
  const savedSims = localStorage.getItem('simulations_db');
  let simulations = savedSims ? JSON.parse(savedSims) : [];

  const relatedSims = simulations.filter((s: any) => s.simulation_id.startsWith(simPrefix));
  let nextNum = 1;

  if (relatedSims.length > 0) {
    const nums = relatedSims.map((s: any) => {
      const parts = s.simulation_id.split('-');
      const lastPart = parts[parts.length - 1];
      return parseInt(lastPart, 10) || 0;
    });
    nextNum = Math.max(...nums) + 1;
  }

  const newSimId = `${simPrefix}${nextNum.toString().padStart(3, '0')}`;

  // ---------------------------------------------------------
  // 4. NUEVO: LLAMADA A APACHE AIRFLOW (El Orquestador)
  // ---------------------------------------------------------
  // Usamos el puerto 18080 que es donde escucha Airflow
 const airflowUrl = `http://138.4.21.13:18080/api/v2/dags/PIPE-SILENTNODE-001/dagRuns`;

  try {
    const response = await fetch(airflowUrl, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': 'Basic ' + btoa('airflow:airflow') 
      },
      body: JSON.stringify({
        conf: { "ckt_baseline_id": "CKT-BASE-v1.0" }
      })
    });

    if (!response.ok) {
      console.error(`Airflow devolvió un error: ${response.status} ${response.statusText}`);
      // Podrías mostrar el Toast de error aquí si quisieras
    } else {
      const data = await response.json();
      console.log("¡Pipeline disparado en Airflow con éxito!", data);
    }
  } catch (error) {
    console.error("Fallo de red al conectar con Airflow:", error);
  }
  // ---------------------------------------------------------

  // 5. Crear el objeto Simulación basado en tu esquema JSON
  const newSimulation = {
    simulation_id: newSimId,
    pipeline_id: pipelineId.value,
    pipeline_name: pipelineId.value,
    status: 'Running',
    mission_characterization_id: "MC-SILENTNODE-2025-01",
    metadata: {
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
      created_by: "current-user"
    }
  };

  // 6. Guardar en LocalStorage y navegar al Executor
  simulations.push(newSimulation);
  localStorage.setItem('simulations_db', JSON.stringify(simulations));

  router.push('/execution/simulations/' + newSimId);
};

*/

///////////////////////////////////////////////////////////////////////////////////////////////
///////////////////////////////////////////////////////////////////////////////////////////////
const runPipeline = async () => {
  pipelineStatus.value = 'tested';
  await savePipeline(false);

  const match = pipelineId.value.match(/^(.*?)(?:\s*(\(\d+\)))?$/);
  const baseName = match ? match[1].trim() : pipelineId.value.trim();
  const suffix = match && match[2] ? match[2] : '';

  const initials = baseName
    .split(/[\s_-]+/)
    .map(word => word.charAt(0))
    .filter(Boolean)
    .join('')
    .toUpperCase();

  const simPrefix = `SIM-${initials}${suffix}-`;

  const savedSims = localStorage.getItem('simulations_db');
  let simulations = savedSims ? JSON.parse(savedSims) : [];

  const relatedSims = simulations.filter((s: any) => s.simulation_id.startsWith(simPrefix));
  let nextNum = 1;

  if (relatedSims.length > 0) {
    const nums = relatedSims.map((s: any) => {
      const parts = s.simulation_id.split('-');
      const lastPart = parts[parts.length - 1];
      return parseInt(lastPart, 10) || 0;
    });
    nextNum = Math.max(...nums) + 1;
  }

  const newSimId = `${simPrefix}${nextNum.toString().padStart(3, '0')}`;

  try {
    const executionResult = await createExecutionInBackend();

    const newSimulation = {
      simulation_id: newSimId,
      execution_id: executionResult.execution_id,
      pipeline_id: pipelineId.value,
      pipeline_name: pipelineId.value,
      status: executionResult.status,
      mission_characterization_id: "MC-SILENTNODE-2025-01",
      metadata: {
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
        created_by: "current-user"
      }
    };

    simulations.push(newSimulation);
    localStorage.setItem('simulations_db', JSON.stringify(simulations));

    router.push('/execution/simulations/' + newSimId);
  } catch (error) {
    openModal({
      title: 'Backend error',
      message: 'The execution could not be created in the backend.',
      buttonText: 'Continue',
      action: closeModal
    });
  }
};
///////////////////////////////////////////////////////////////////////////////////////////////
///////////////////////////////////////////////////////////////////////////////////////////////


const handleOverview = () => {
  router.push('/execution/simulations');
};
</script>

<template>
  <div class="add-pipeline-view">
    <nav class="breadcrumbs">
      <span>Simulation Environment</span> &gt; 
      <span>Available Pipelines</span> &gt; 
      <span class="active">{{ pipelineId }}</span>
    </nav>

    <div class="top-nav">
      <button class="btn-back" @click="handleBackOrCancel">&lt; Back</button>
      <button class="btn-primary" @click="handleOverview">Overview</button>
    </div>

    <div class="stepper-container">
      <div class="step completed"><div class="circle">1</div><span class="step-label">Problems</span></div><div class="step-line"></div>
      <div class="step completed"><div class="circle">2</div><span class="step-label">Mission Characterization</span></div><div class="step-line"></div>
      <div class="step active"><div class="circle">3</div><span class="step-label">Pipelines Design</span></div>
    </div>

    <div class="pipeline-header">
      <h2 
        contenteditable="true" 
        class="editable-h2"
        v-text="pipelineId"
        @blur="updatePipelineName"
        @keydown.enter.prevent="handleEnter"
      ></h2>
      
      <div class="pipeline-actions">
        <button class="btn-outline-teal" @click="handleBackOrCancel"><img src="/actions/Close.svg"> Cancel</button>
        <button class="btn-primary" @click="savePipeline(false)"><img src="/actions/Save.svg"> Save Changes</button>
        <button class="btn-outline-teal" @click="exportPipeline"><img src="/actions/Export.svg"> Export</button>
        <button class="btn-outline-teal" @click="runPipeline"><img src="/actions/Play.svg"> Run</button>
      </div>
    </div>

    <div class="designer-layout">
      
      <div class="designer-main">
        <div class="panel-box models-box">
          <div class="box-header"><h3>Available Models</h3><p>Drag and drop the entities to add items to the mission.</p></div>
          <div class="models-list">
            <div v-for="model in availableModels" :key="model.id" class="model-item" :class="{ 'is-selected': selectedLibraryModel?.id === model.id }" draggable="true" @dragstart="onDragStart($event, model)" @click="selectLibraryModel(model)">
              <strong>{{ model.name }}</strong> - {{ model.desc }}
            </div>
          </div>
        </div>

        <div class="panel-box canvas-box">
          <div class="box-header"><h3>Mission Analysis Pipeline Viewer</h3></div>
          <div class="canvas-area" ref="canvasRef" @dragover.prevent @drop="onDrop" @mousedown.self="onCanvasMouseDown" @mousemove="onCanvasMouseMove" @mouseup="onCanvasMouseUp" @mouseleave="onCanvasMouseUp">
            <div class="canvas-controls">
              <button @click="handleHelpAlert"><img src="/actions/BotonQueNoSeQueHace.svg" alt="Ayuda"></button>
              <div class="search-wrapper"><button class="search-icon" @click="showSearch = !showSearch"><img src="/Search.svg" alt="Search"></button><input v-if="showSearch" v-model="canvasSearchQuery" type="text" placeholder="Find model..." class="canvas-search-input"/></div>
              <button @click="zoomIn">+</button><button @click="zoomOut">-</button><button @click="toggleFullscreen">⛶</button>
            </div>

            <div class="canvas-content" :style="{ transform: `translate(${panX}px, ${panY}px) scale(${zoomLevel})` }">
              <svg class="connections-layer">
                <defs><marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#64748B" /></marker></defs>
                <path v-for="conn in connections" :key="conn.id" :d="calculatePath(conn.source, conn.target)" stroke="#64748B" stroke-width="2" fill="none" marker-end="url(#arrow)" />
                <path v-if="isConnecting" :d="calculateTempPath()" stroke="#0F92A3" stroke-width="2" stroke-dasharray="5,5" fill="none" />
              </svg>

              <div v-for="node in canvasNodes" :key="node.instanceId" class="canvas-node" :class="{ 'node-active': selectedCanvasNode?.instanceId === node.instanceId, 'node-dimmed': isNodeDimmed(node.name) }" :style="{ top: node.y + 'px', left: node.x + 'px' }" @mousedown.stop="onNodeMouseDown(node, $event)">
                <div class="port port-in" @mouseup.stop="finishConnection(node)"></div>
                {{ node.name }}
                <div class="port port-out" @mousedown.stop="startConnection(node, $event)"></div>
              </div>
            </div>
            <div v-if="canvasNodes.length === 0" class="empty-canvas-text">Drop models here...</div>
          </div>
        </div>
      </div>

      <aside v-if="selectedLibraryModel" class="side-panel lib-panel">
        <div class="side-panel-header"><h3>{{ selectedLibraryModel.name }}</h3><button class="close-btn" @click="selectedLibraryModel = null">✕</button></div>
        <p class="panel-desc">{{ selectedLibraryModel.desc }}</p>
        <div class="config-section" v-if="selectedLibraryModel.inputs"><h4>Input Data Samples</h4><span class="tag-gray" v-for="tag in selectedLibraryModel.inputs" :key="tag">{{ tag }}</span></div>
        <div class="config-section" v-if="selectedLibraryModel.outputs"><h4>Output Data Samples</h4><span class="tag-gray" v-for="tag in selectedLibraryModel.outputs" :key="tag">{{ tag }}</span></div>
        <div class="config-section" v-if="selectedLibraryModel.intermediate"><h4>Intermediate Variables and Parameters</h4><div class="tags-row"><span class="tag-gray" v-for="tag in selectedLibraryModel.intermediate" :key="tag">{{ tag }}</span></div></div>
        <div class="diagram-section"><div class="arrow">⟶</div><div class="diagram-box"><strong>{{ selectedLibraryModel.name }}</strong></div><div class="arrow">⟶</div></div>
        <div class="compatibility-grid">
          <div v-if="selectedLibraryModel.compatibleInputs"><h4>Compatible Inputs</h4><span class="tag-gray" v-for="tag in selectedLibraryModel.compatibleInputs" :key="tag">{{ tag }}</span></div>
          <div v-if="selectedLibraryModel.compatibleOutputs"><h4>Compatible Output</h4><span class="tag-gray" v-for="tag in selectedLibraryModel.compatibleOutputs" :key="tag">{{ tag }}</span></div>
        </div>
        <div class="config-section code-preview" v-if="selectedLibraryModel.jsonFormat"><h4>Input Data Model Format</h4><pre><code>{{ selectedLibraryModel.jsonFormat }}</code></pre></div>
      </aside>

      <aside v-if="selectedCanvasNode" class="side-panel config-panel">
        <div class="side-panel-header"><h3>Configuration Panel</h3><button class="close-btn" @click="selectedCanvasNode = null">✕</button></div>
        <div class="config-group">
          <h4 class="group-title">Analysis Model</h4>
          <div class="form-field"><label>Name</label><input type="text" v-model="selectedCanvasNode.name" class="input-text" /></div>
          <div class="slider-field" v-for="(val, key) in selectedCanvasNode.parameters" :key="key">
            <div class="slider-labels"><span>{{ formatParamLabel(key as string) }}:</span><strong>{{ Number(selectedCanvasNode.parameters[key]).toFixed(1) }}</strong></div>
            <input type="range" v-model.number="selectedCanvasNode.parameters[key]" min="0" max="1" step="0.1" class="slider-input" />
          </div>
        </div>
        <div class="config-group" v-if="selectedCanvasNode.execution">
          <h4 class="group-title">Simulation Model</h4>
          <div class="form-field"><label>Execution Mode</label><select v-model="selectedCanvasNode.execution.mode" class="input-select"><option>Single Run</option><option>Monte Carlo</option></select></div>
          <div class="form-field"><label>Duration (Hours)</label><input type="number" v-model.number="selectedCanvasNode.execution.duration" class="input-text" min="1"/></div>
          <div class="form-field"><label>Level of Human Intervention</label><select v-model="selectedCanvasNode.execution.intervention" class="input-select"><option>Fully Automated</option><option>Semi Automated</option><option>Full Human Supervision</option></select></div>
        </div>
        <div class="config-group" v-if="selectedCanvasNode.outputConfig">
          <h4 class="group-title">Output Configuration</h4>
          <div class="form-field"><label>Variables</label><select class="input-select"><option>{{ selectedCanvasNode.outputConfig.variables }}</option></select></div>
          <div class="form-field"><label>Visualization Preferences</label><select class="input-select"><option>{{ selectedCanvasNode.outputConfig.visualization }}</option></select></div>
        </div>
      </aside>
    </div>

    <Teleport to="body">
      <div v-if="showModal" class="modal-overlay" @click.self="closeModal">
        <div class="custom-modal">
          <div class="modal-header">
            <h3>{{ modalConfig.title }}</h3>
            <button class="close-btn" @click="closeModal">✕</button>
          </div>
          <div class="modal-body">
            <svg class="warning-icon" width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M12 2L1 21h22L12 2z" fill="#F59E0B" stroke="#F59E0B" stroke-width="2" stroke-linejoin="round"/>
              <path d="M12 9v5" stroke="white" stroke-width="2" stroke-linecap="round"/>
              <path d="M12 17v.01" stroke="white" stroke-width="2" stroke-linecap="round"/>
            </svg>
            <p v-html="modalConfig.message"></p>
          </div>
          <div class="modal-footer">
            <button class="btn-primary" @click="modalConfig.action">{{ modalConfig.buttonText }}</button>
          </div>
        </div>
      </div>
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

<style scoped>
/* TODO TU CSS BASE INTACTO */
.add-pipeline-view { display: flex; flex-direction: column; gap: 16px; height: 100%; }
.breadcrumbs { font-size: 12px; color: #0F92A3; }
.breadcrumbs .active { color: #334155; }
.top-nav { display: flex; justify-content: space-between; align-items: center; }
.btn-back { background: none; border: none; color: #0F92A3; font-weight: 500; cursor: pointer; padding: 0; }
.btn-primary, .btn-outline-teal { display: flex; align-items: center; gap: 6px; padding: 6px 12px; border-radius: 4px; font-weight: 500; font-size: 13px; cursor: pointer; overflow: hidden; transition: all 0.2s; }
.btn-primary { background-color: #0F92A3; color: white; border: none; }
.btn-outline-teal { background: white; color: #0F92A3; border: 1px solid #0F92A3; }
.btn-primary:hover { background-color: #0d7a8a; }
.btn-outline-teal:hover { background-color: #F0FBFC; }
.btn-primary img, .btn-outline-teal img { width: 14px; height: 14px; transform: translateY(40px); transition: all 0.2s; }
.btn-primary img { filter: drop-shadow(white 0px -40px); }
.btn-outline-teal img { filter: drop-shadow(#0F92A3 0px -40px); }
.stepper-container { display: flex; align-items: center; justify-content: space-between; width: 100%; }
.step { display: flex; align-items: center; gap: 8px; color: #0F92A3; font-weight: 500; }
.step-line { flex-grow: 1; height: 1px; background-color: #CBD5E1; margin: 0 16px; }
.circle { width: 24px; height: 24px; border-radius: 50%; background-color: #0F92A3; color: white; display: flex; align-items: center; justify-content: center; font-size: 12px; }
.pipeline-header { display: flex; justify-content: space-between; align-items: center; margin-top: 8px; }
.pipeline-header h2 { margin: 0; font-size: 20px; color: #1E293B; }
.pipeline-actions { display: flex; gap: 8px; }
.designer-layout { display: flex; gap: 16px; flex-grow: 1; min-height: 600px; }
.designer-main { display: flex; flex-direction: column; gap: 16px; flex-grow: 1; }
.panel-box { background: white; border: 1px solid #CBD5E1; border-radius: 8px; display: flex; flex-direction: column; }
.box-header { padding: 12px 16px; border-bottom: 1px solid #F1F5F9; }
.box-header h3 { margin: 0; font-size: 16px; color: #1E293B; }
.box-header p { margin: 4px 0 0 0; font-size: 12px; color: #64748B; }
.models-list { padding: 12px; display: flex; flex-direction: column; gap: 8px; max-height: 200px; overflow-y: auto; }
.model-item { background: #F8FAFB; padding: 8px 12px; border-radius: 4px; font-size: 13px; color: #334155; cursor: grab; border: 1px solid transparent; }
.model-item:active { cursor: grabbing; }
.model-item:hover { background: #F1F5F9; }
.model-item.is-selected { background: #E0F7FA; border-color: #0F92A3; }
.canvas-box { flex-grow: 1; display: flex; flex-direction: column; min-height: 400px; }
.canvas-area { position: relative; flex-grow: 1; background: #F8FAFB; overflow: hidden; border-bottom-left-radius: 8px; border-bottom-right-radius: 8px; cursor: grab; }
.canvas-area:active { cursor: grabbing; }
.canvas-area:fullscreen { background: #F8FAFB; padding: 24px; }
.canvas-content { width: 100%; height: 100%; transform-origin: 0 0; position: relative; }
.canvas-controls { position: absolute; left: 16px; top: 16px; display: flex; flex-direction: column; background: white; border: 1px solid #CBD5E1; border-radius: 4px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); z-index: 10; }
.canvas-controls button { background: none; border: none; border-bottom: 1px solid #E2E8F0; padding: 8px 12px; cursor: pointer; color: #475569; font-weight: bold; font-size: 14px; }
.canvas-controls button:last-child { border-bottom: none; }
.canvas-controls button:hover { background-color: #F1F5F9; }
.search-wrapper { position: relative; border-bottom: 1px solid #E2E8F0; }
.search-wrapper button { border-bottom: none; }
.search-wrapper img { width: 14px; height: 14px; opacity: 0.7; }
.canvas-search-input { position: absolute; left: 100%; top: 0; margin-left: 8px; padding: 8px 12px; border: 1px solid #0F92A3; border-radius: 4px; outline: none; font-size: 12px; width: 150px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }
.connections-layer { position: absolute; top: 0; left: 0; width: 100%; height: 100%; pointer-events: none; z-index: 1; overflow: visible; }
.canvas-node { position: absolute; background: white; border: 1px solid #94A3B8; padding: 8px 16px; border-radius: 4px; font-size: 12px; color: #1E293B; cursor: grab; box-shadow: 0 2px 4px rgba(0,0,0,0.05); transform: translate(-50%, -50%); user-select: none; transition: opacity 0.2s, box-shadow 0.2s; width: 220px; text-align: center; z-index: 2;}
.canvas-node:active { cursor: grabbing; }
.canvas-node.node-active { border-color: #0F92A3; box-shadow: 0 0 0 2px rgba(15, 146, 163, 0.2); z-index: 5; }
.canvas-node.node-dimmed { opacity: 0.2; pointer-events: none; }
.empty-canvas-text { position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); color: #94A3B8; font-weight: 500; pointer-events: none; }
.port { position: absolute; top: 50%; width: 12px; height: 12px; background: #CBD5E1; border: 2px solid white; border-radius: 50%; transform: translateY(-50%); cursor: crosshair; transition: background 0.2s, transform 0.2s; pointer-events: auto; }
.port:hover { background: #0F92A3; transform: translateY(-50%) scale(1.3); }
.port-in { left: -6px; }
.port-out { right: -6px; }
.side-panel { width: 320px; background: white; border: 1px solid #CBD5E1; border-radius: 8px; padding: 20px; display: flex; flex-direction: column; gap: 16px; flex-shrink: 0; box-shadow: -4px 0 15px rgba(0,0,0,0.02); overflow-y: auto; padding-bottom: 24px;}
.side-panel-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 8px;}
.side-panel-header h3 { margin: 0; font-size: 18px; color: #1E293B; line-height: 1.3; font-weight: 600;}
.close-btn { background: none; border: none; color: #94A3B8; font-size: 16px; cursor: pointer; }
.panel-desc { font-size: 13px; color: #334155; margin: 0; line-height: 1.5; }
.config-section h4 { font-size: 11px; color: #64748B; margin: 0 0 8px 0; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px;}
.tag-gray { display: inline-block; background: #F1F5F9; color: #475569; padding: 4px 8px; border-radius: 4px; border: 1px solid #E2E8F0; font-size: 11px; margin: 2px; }
.tags-row { display: flex; gap: 6px; flex-wrap: wrap; }
.diagram-section { display: flex; align-items: center; justify-content: center; gap: 12px; margin: 16px 0; color: #475569; }
.diagram-box { border: 1px solid #94A3B8; padding: 12px 16px; border-radius: 6px; font-size: 13px; color: #1E293B; background: white;}
.arrow { font-size: 20px; color: #64748B; }
.compatibility-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.compatibility-grid h4 { font-size: 11px; color: #64748B; margin: 0 0 8px 0; }
.code-preview pre { background: white; padding: 12px; border-radius: 6px; border: 1px solid #E2E8F0; font-size: 11px; color: #334155; overflow-x: auto; margin: 0; line-height: 1.4;}
.editable-h2 { margin: 0; font-size: 20px; color: #1E293B; outline: none; cursor: text; border-bottom: 1px dashed transparent; transition: border-color 0.2s; min-width: 150px; }
.editable-h2:hover, .editable-h2:focus { border-bottom-color: #94A3B8; }
.config-group { margin-bottom: 24px; }
.group-title { font-size: 15px; font-weight: 600; color: #1E293B; margin: 0 0 16px 0; padding-bottom: 8px; border-bottom: 1px solid #F1F5F9; }
.form-field { margin-bottom: 12px; display: flex; flex-direction: column; gap: 6px; }
.form-field label { font-size: 12px; color: #475569; }
.input-text, .input-select { width: 100%; padding: 8px 10px; border: 1px solid #CBD5E1; border-radius: 4px; font-size: 13px; color: #1E293B; outline: none; background: white;}
.input-text:focus, .input-select:focus { border-color: #0F92A3; }
.slider-field { margin-bottom: 16px; }
.slider-labels { display: flex; justify-content: space-between; font-size: 12px; color: #475569; margin-bottom: 6px; }
.slider-labels strong { color: #1E293B; }
.slider-input { appearance: none; width: 100%; height: 4px; background: #E2E8F0; border-radius: 2px; outline: none; }
.slider-input::-webkit-slider-thumb { -webkit-appearance: none; appearance: none; width: 16px; height: 16px; border-radius: 50%; background: white; border: 2px solid #0F92A3; cursor: pointer; }
.slider-input::-moz-range-thumb { width: 16px; height: 16px; border-radius: 50%; background: white; border: 2px solid #0F92A3; cursor: pointer; }

/* --- ESTILOS DEL MODAL PERSONALIZADO --- */
.modal-overlay {
  position: fixed;
  top: 0; left: 0; width: 100vw; height: 100vh;
  background: rgba(15, 23, 42, 0.4);
  display: flex; align-items: center; justify-content: center;
  z-index: 10000;
}
.custom-modal {
  background: white;
  border-radius: 8px;
  width: 400px;
  box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
  overflow: hidden;
  font-family: 'Roboto', sans-serif;
}
.modal-header {
  background: #F8FAFB;
  padding: 12px 16px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid #E2E8F0;
}
.modal-header h3 {
  margin: 0; font-size: 16px; color: #1E293B; font-weight: 600;
}
.modal-header .close-btn {
  color: #0F92A3; font-size: 18px; background: none; border: none; cursor: pointer;
}
.modal-body {
  padding: 24px 20px;
  display: flex;
  align-items: flex-start;
  gap: 12px;
}
.warning-icon {
  flex-shrink: 0;
  margin-top: 2px;
}
.modal-body p {
  margin: 0; font-size: 14px; color: #334155; line-height: 1.5;
}
.modal-footer {
  padding: 16px 20px;
  display: flex;
  justify-content: flex-end;
  background: white;
}
.modal-footer .btn-primary {
  background: #0F92A3; color: white; border: none; padding: 8px 16px; border-radius: 4px; font-weight: 500; font-size: 13px; cursor: pointer;
}
.modal-footer .btn-primary:hover { background: #0d7a8a; }

/* --- TOAST DE ÉXITO (POP-UP GLOBAL) --- */
.success-toast {
  position: fixed;
  top: 80px; 
  right: 24px;
  background: white;
  border: 1px solid #84CC16;
  border-radius: 4px;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 16px;
  min-width: 300px;
  z-index: 9999;
  font-family: 'Roboto', sans-serif;
}

.toast-icon {
  margin-top: 2px;
}

.toast-content h4 {
  margin: 0 0 4px 0;
  color: #65A30D; 
  font-size: 15px;
  font-weight: 500;
}

.toast-content p {
  margin: 0;
  color: #334155;
  font-size: 13px;
}

.toast-close {
  background: none;
  border: none;
  color: #64748B;
  font-size: 16px;
  cursor: pointer;
  margin-left: auto;
  padding: 0;
}

.toast-close:hover {
  color: #0F172A;
}

/* Animación de entrada y salida */
.toast-slide-enter-active,
.toast-slide-leave-active {
  transition: all 0.3s ease;
}
.toast-slide-enter-from,
.toast-slide-leave-to {
  opacity: 0;
  transform: translateX(30px);
}
</style>