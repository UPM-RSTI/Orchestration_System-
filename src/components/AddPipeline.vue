<script setup lang="ts">
import { ref } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();

// Simulamos que el usuario ha hecho cambios (ponlo a false cuando guardes)
const isDirty = ref(true); 
const pipelineId = ref('PIPE-SN-001');

// Lista completa de modelos disponibles (Unificado con la captura)
const availableModels = ref([
  { id: 'm1', name: 'Cyber ISR', desc: 'Normalize sensor/telemetry and intelligence feeds.' },
  { id: 'm2', name: 'Threat Generation', desc: 'Produce candidate threat scenarios (attackers, TTPs).' },
  { id: 'm3', name: 'Risk Assessment', desc: 'Compute probability, impact, MoS decrement per mission objective.' },
  { id: 'm4', name: 'Exposure/Propagation Simulation', desc: 'Simulate lateral movement and mission propagation, compute cumulative mission impact (\u0394MoS) per objective.' },
  { id: 'm5', name: 'Countermeasure Planner (Proactive)', desc: 'Evaluate mitigation alternatives, cost/effectiveness.' },
  { id: 'm6', name: 'Countermeasure Executor (Reactive)', desc: 'Generate recommended reactive actions (isolation, blacklists).' },
  { id: 'm7', name: 'Trade-off Optimizer', desc: 'Select countermeasure subset to maximize MoS subject to constraints (time, resources).' },
  { id: 'm8', name: 'Visualization/ATT&CK Mapper', desc: 'Map detected TTPs to MITRE and produce heatmaps.' },
  { id: 'm9', name: 'Metrics Aggregator & Scorecard', desc: 'Compile objective scores and mission success probability.' }
]);

// Nodos que el usuario ha arrastrado al lienzo
const canvasNodes = ref<any[]>([]);

// Nodo actualmente seleccionado para mostrar en el panel derecho
const selectedNode = ref<any | null>(null);

// --- NAVEGACIÓN Y ALERTAS ---
const handleBackOrCancel = () => {
  if (isDirty.value) {
    const confirmLeave = confirm("You have unsaved changes. Are you sure you want to leave?");
    if (!confirmLeave) return;
  }
  router.push('/');
};

// --- LÓGICA DRAG & DROP NATIVA ---
const onDragStart = (event: DragEvent, model: any) => {
  if (event.dataTransfer) {
    // Pasamos el ID del modelo arrastrado en formato texto
    event.dataTransfer.setData('modelId', model.id);
    event.dataTransfer.effectAllowed = 'copy';
  }
};

const onDrop = (event: DragEvent) => {
  const modelId = event.dataTransfer?.getData('modelId');
  if (modelId) {
    const model = availableModels.value.find(m => m.id === modelId);
    if (model) {
      // Lo añadimos al lienzo (simulando que le damos coordenadas)
      canvasNodes.value.push({
        ...model,
        instanceId: Date.now() + Math.random(), // ID único para esta instancia en el lienzo
        x: event.offsetX,
        y: event.offsetY
      });
      isDirty.value = true;
    }
  }
};

const selectNode = (node: any) => {
  selectedNode.value = node;
};

const updatePipelineName = (event: Event) => {
  const target = event.target as HTMLElement;
  pipelineId.value = target.innerText.trim();
  isDirty.value = true;
};

const handleEnter = (event: KeyboardEvent) => {
  const target = event.target as HTMLElement;
  target.blur(); // Quitamos el foco del H2
};
</script>

<template>
  <div class="add-pipeline-view">
    <nav class="breadcrumbs">
      <span>Simulation Environment</span> &gt; 
      <span>Available Pipelines</span> &gt; 
      <span>Available Pipelines MC-SILENTNODE-2025-01</span> &gt; 
      <span class="active">{{ pipelineId }}</span>
    </nav>

    <div class="top-nav">
      <button class="btn-back" @click="handleBackOrCancel">&lt; Back</button>
      <button class="btn-primary">Overview</button>
    </div>

    <div class="stepper-container">
      <div class="step completed">
        <div class="circle">1</div><span class="step-label">Problems</span>
      </div>
      <div class="step-line"></div>
      <div class="step completed">
        <div class="circle">2</div><span class="step-label">Mission Characterization</span>
      </div>
      <div class="step-line"></div>
      <div class="step active">
        <div class="circle">3</div><span class="step-label">Pipelines Design</span>
      </div>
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
        <button class="btn-outline-teal" @click="handleBackOrCancel">
          <img src="/public/actions/Close.svg"> Cancel
        </button>
        <button class="btn-primary">
          <img src="/public/actions/Save.svg"> Save Changes
        </button>
        <button class="btn-outline-teal">
          <img src="/public/actions/Export.svg"> Export
        </button>
        <button class="btn-outline-teal">
          <img src="/public/actions/Play.svg"> Run
        </button>
      </div>
    </div>

    <div class="designer-layout">
      
      <div class="designer-main">
        
        <div class="panel-box models-box">
          <div class="box-header">
            <h3>Available Models</h3>
            <p>Drag and drop the entities to add items to the mission.</p>
          </div>
          <div class="models-list">
            <div 
              v-for="model in availableModels" 
              :key="model.id" 
              class="model-item"
              :class="{ 'is-selected': selectedNode?.id === model.id }"
              draggable="true"
              @dragstart="onDragStart($event, model)"
              @click="selectNode(model)"
            >
              <strong>{{ model.name }}</strong> - {{ model.desc }}
            </div>
          </div>
        </div>

        <div class="panel-box canvas-box">
          <div class="box-header">
            <h3>Mission Analysis Pipeline Viewer</h3>
          </div>
          <div 
            class="canvas-area" 
            @dragover.prevent 
            @drop="onDrop"
          >
            <div class="canvas-controls">
              <button>⋮⋮</button>
              <button class="search-icon"><img src="/public/Search.svg"></button>
              <button>+</button>
              <button>-</button>
              <button>⛶</button>
            </div>

            <div 
              v-for="node in canvasNodes" 
              :key="node.instanceId"
              class="canvas-node"
              :class="{ 'node-active': selectedNode?.instanceId === node.instanceId }"
              :style="{ top: node.y + 'px', left: node.x + 'px' }"
              @click="selectNode(node)"
            >
              {{ node.name }}
            </div>
            
            <div v-if="canvasNodes.length === 0" class="empty-canvas-text">
              Drop models here...
            </div>
          </div>
        </div>
      </div>

      <aside v-if="selectedNode" class="side-panel">
        <div class="side-panel-header">
          <h3>{{ selectedNode.name }}</h3>
          <button class="close-btn" @click="selectedNode = null">✕</button>
        </div>
        <p class="panel-desc">{{ selectedNode.desc }}</p>
        
        <div class="config-section">
          <h4>Input Data Samples</h4>
          <span class="tag-gray">Threat Likelihood vectors</span>
        </div>
        
        <div class="config-section">
          <h4>Output Data Samples</h4>
          <span class="tag-gray">Risk Matrix</span>
        </div>

        <div class="config-section">
          <h4>Intermediate Variables and Parameters</h4>
          <div class="tags-row">
            <span class="tag-gray">CIA weights</span>
            <span class="tag-gray">CVSS means</span>
          </div>
        </div>

        <div class="config-section code-preview">
          <h4>Input Data Model Format</h4>
          <pre><code>{
  "threat_id": "T001",
  "threat_name": "Phishing Attack"
}</code></pre>
        </div>
      </aside>

    </div>
  </div>
</template>

<style scoped>
.add-pipeline-view {
  display: flex;
  flex-direction: column;
  gap: 16px;
  height: 100%;
}

/* Navegación base (se parece a la de la lista) */
.breadcrumbs { font-size: 12px; color: #0F92A3; }
.breadcrumbs .active { color: #334155; }
.top-nav { display: flex; justify-content: space-between; align-items: center; }
.btn-back { background: none; border: none; color: #0F92A3; font-weight: 500; cursor: pointer; padding: 0; }

/* Botones */

/* Botones unificados del sistema */
.btn-primary, .btn-outline-teal {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 4px;
  font-weight: 500;
  font-size: 13px;
  cursor: pointer;
  overflow: hidden; /* Clave para el truco del color */
  transition: all 0.2s;
}

/* Colores de fondo y texto */
.btn-primary {
  background-color: #0F92A3;
  color: white;
  border: none;
}

.btn-outline-teal {
  background: white;
  color: #0F92A3;
  border: 1px solid #0F92A3;
}

/* Efectos Hover */
.btn-primary:hover { background-color: #0d7a8a; }
.btn-outline-teal:hover { background-color: #F0FBFC; }

/* --- TRUCO DE COLOR PARA LOS ICONOS --- */
.btn-primary img, .btn-outline-teal img {
  width: 14px;
  height: 14px;
  transform: translateY(40px); /* Ocultamos el icono original negro */
  transition: all 0.2s;
}

/* Sombra blanca para el botón primario */
.btn-primary img {
  filter: drop-shadow(white 0px -40px);
}

/* Sombra Teal para los botones con borde */
.btn-outline-teal img {
  filter: drop-shadow(#0F92A3 0px -40px);
}

/* Stepper */
.stepper-container { display: flex; align-items: center; justify-content: space-between; width: 100%; }
.step { display: flex; align-items: center; gap: 8px; color: #0F92A3; font-weight: 500; }
.step-line { flex-grow: 1; height: 1px; background-color: #CBD5E1; margin: 0 16px; }
.circle { width: 24px; height: 24px; border-radius: 50%; background-color: #0F92A3; color: white; display: flex; align-items: center; justify-content: center; font-size: 12px; }

/* Header Pipeline */
.pipeline-header { display: flex; justify-content: space-between; align-items: center; margin-top: 8px; }
.pipeline-header h2 { margin: 0; font-size: 20px; color: #1E293B; }
.pipeline-actions { display: flex; gap: 8px; }

/* --- LAYOUT DEL DESIGNER --- */
.designer-layout {
  display: flex;
  gap: 16px;
  flex-grow: 1;
  min-height: 600px;
}

.designer-main {
  display: flex;
  flex-direction: column;
  gap: 16px;
  flex-grow: 1;
}

.panel-box {
  background: white;
  border: 1px solid #CBD5E1;
  border-radius: 8px;
  display: flex;
  flex-direction: column;
}

.box-header { padding: 12px 16px; border-bottom: 1px solid #F1F5F9; }
.box-header h3 { margin: 0; font-size: 16px; color: #1E293B; }
.box-header p { margin: 4px 0 0 0; font-size: 12px; color: #64748B; }

/* Lista de modelos arrastrables */
.models-list {
  padding: 12px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-height: 200px;
  overflow-y: auto;
}

.model-item {
  background: #F8FAFB;
  padding: 8px 12px;
  border-radius: 4px;
  font-size: 13px;
  color: #334155;
  cursor: grab;
  border: 1px solid transparent;
}
.model-item:active { cursor: grabbing; }
.model-item:hover { background: #F1F5F9; }
.model-item.is-selected { background: #E0F7FA; border-color: #0F92A3; }

/* Lienzo Canvas */
.canvas-box { flex-grow: 1; }
.canvas-area {
  position: relative;
  flex-grow: 1;
  background: #F8FAFB;
  overflow: hidden;
  border-bottom-left-radius: 8px;
  border-bottom-right-radius: 8px;
}

.empty-canvas-text {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  color: #94A3B8;
  font-weight: 500;
  pointer-events: none;
}

.canvas-controls {
  position: absolute;
  left: 16px;
  top: 16px;
  display: flex;
  flex-direction: column;
  background: white;
  border: 1px solid #CBD5E1;
  border-radius: 4px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
  z-index: 10;
}
.canvas-controls button {
  background: none; border: none; border-bottom: 1px solid #E2E8F0;
  padding: 8px; cursor: pointer; color: #475569;
}
.canvas-controls button:last-child { border-bottom: none; }

.canvas-node {
  position: absolute;
  background: white;
  border: 1px solid #94A3B8;
  padding: 8px 16px;
  border-radius: 4px;
  font-size: 12px;
  color: #1E293B;
  cursor: pointer;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
  transform: translate(-50%, -50%); /* Centra el nodo donde se suelta el ratón */
}
.canvas-node.node-active { border-color: #0F92A3; box-shadow: 0 0 0 2px rgba(15, 146, 163, 0.2); }

/* --- PANEL LATERAL DERECHO --- */
.side-panel {
  width: 300px;
  background: white;
  border: 1px solid #CBD5E1;
  border-radius: 8px;
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 16px;
  flex-shrink: 0;
  box-shadow: -4px 0 15px rgba(0,0,0,0.02);
}

.side-panel-header { display: flex; justify-content: space-between; align-items: flex-start; }
.side-panel-header h3 { margin: 0; font-size: 16px; color: #1E293B; line-height: 1.3; }
.close-btn { background: none; border: none; color: #94A3B8; font-size: 16px; cursor: pointer; }

.panel-desc { font-size: 12px; color: #64748B; margin: 0; line-height: 1.4; }

.config-section h4 { font-size: 11px; color: #475569; margin: 0 0 8px 0; font-weight: 600; text-transform: uppercase; }
.tag-gray { display: inline-block; background: #F1F5F9; color: #334155; padding: 4px 8px; border-radius: 4px; border: 1px solid #E2E8F0; font-size: 11px; }
.tags-row { display: flex; gap: 8px; flex-wrap: wrap; }

.code-preview pre {
  background: #F8FAFB;
  padding: 12px;
  border-radius: 4px;
  border: 1px solid #E2E8F0;
  font-size: 11px;
  color: #334155;
  overflow-x: auto;
  margin: 0;
}

/* Título editable H2 */
.editable-h2 {
  margin: 0; 
  font-size: 20px; 
  color: #1E293B;
  outline: none;
  cursor: text;
  border-bottom: 1px dashed transparent;
  transition: border-color 0.2s;
  min-width: 150px; /* Para que no colapse si borras todo */
}

.editable-h2:hover, .editable-h2:focus {
  border-bottom-color: #94A3B8; /* Muestra una sutil línea gris al pasar el ratón o editar */
}
</style>