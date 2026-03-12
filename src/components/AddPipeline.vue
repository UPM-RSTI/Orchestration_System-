<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();

// Controla si hay cambios sin guardar para avisar al usuario antes de salir
const isDirty = ref(true); 

// El nombre o ID actual de la pipeline
const pipelineId = ref('PIPE-SN-001');

// Lista completa de modelos disponibles que el usuario puede arrastrar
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

// Lista reactiva que guarda los nodos que ya se han soltado en el lienzo
const canvasNodes = ref<any[]>([]);

// Guarda el nodo al que le hemos hecho clic para mostrar sus detalles en el panel derecho
const selectedNode = ref<any | null>(null);

// --- NAVEGACIÓN Y ALERTAS ---

// Comprueba si hay cambios sin guardar antes de salir. Si los hay, muestra una alerta.
// Si el usuario acepta (o no había cambios), lo devuelve a la página principal.
const handleBackOrCancel = () => {
  if (isDirty.value) {
    const confirmLeave = confirm("You have unsaved changes. Are you sure you want to leave?");
    if (!confirmLeave) return;
  }
  router.push('/');
};

// --- EDICIÓN DEL TÍTULO (H2) ---

// Se ejecuta al quitar el foco del título H2 editable. 
// Guarda el texto escrito y marca el documento como "modificado" (dirty).
const updatePipelineName = (event: Event) => {
  const target = event.target as HTMLElement;
  pipelineId.value = target.innerText.trim();
  isDirty.value = true;
};

// Se ejecuta al pulsar "Enter" mientras editas el título H2.
// Quita el foco (hace un blur) para evitar que se cree un salto de línea en el H2.
const handleEnter = (event: KeyboardEvent) => {
  const target = event.target as HTMLElement;
  target.blur();
};

// --- ESTADO DEL LIENZO (CÁMARA Y ZOOM) ---
const canvasRef = ref<HTMLElement | null>(null); // Referencia al div del lienzo en el HTML
const zoomLevel = ref(1); // Nivel de zoom (1 = 100%)
const panX = ref(0); // Posición X de la cámara (para mover el fondo)
const panY = ref(0); // Posición Y de la cámara (para mover el fondo)
const showSearch = ref(false); // Controla si se muestra el input de búsqueda
const canvasSearchQuery = ref(''); // Guarda el texto que estamos buscando

// Aumenta el nivel de zoom hasta un máximo del 200% (2)
const zoomIn = () => { zoomLevel.value = Math.min(zoomLevel.value + 0.1, 2); };

// Reduce el nivel de zoom hasta un mínimo del 40% (0.4)
const zoomOut = () => { zoomLevel.value = Math.max(zoomLevel.value - 0.1, 0.4); };

// Activa o desactiva el modo pantalla completa para el área del lienzo usando la API del navegador
const toggleFullscreen = () => {
  if (!document.fullscreenElement) {
    canvasRef.value?.requestFullscreen().catch(err => console.error(err));
  } else {
    document.exitFullscreen();
  }
};

// Comprueba si un nodo debe difuminarse (ponerse transparente) porque no coincide con la búsqueda
const isNodeDimmed = (nodeName: string) => {
  if (!canvasSearchQuery.value) return false;
  return !nodeName.toLowerCase().includes(canvasSearchQuery.value.toLowerCase());
};

// Selecciona un nodo para abrir el panel derecho con sus opciones
const selectNode = (node: any) => {
  selectedNode.value = node;
};

// --- LÓGICA DE ARRASTRE Y CÁMARA (DRAG & DROP Y PANNING) ---
let activeDragNode: any = null; // Nodo que estamos arrastrando en este momento
let offsetX = 0; // Distancia en X desde donde clicamos hasta la esquina del nodo
let offsetY = 0; // Distancia en Y desde donde clicamos hasta la esquina del nodo

let isPanning = false; // Indica si estamos moviendo el fondo (cámara)
let startPanX = 0; // Posición inicial X al empezar a mover la cámara
let startPanY = 0; // Posición inicial Y al empezar a mover la cámara

// Se ejecuta al arrastrar un modelo desde la lista izquierda. 
// Guarda el ID del modelo para saber qué estamos arrastrando.
const onDragStart = (event: DragEvent, model: any) => {
  if (event.dataTransfer) {
    event.dataTransfer.setData('modelId', model.id);
    event.dataTransfer.effectAllowed = 'copy';
  }
};

// Se ejecuta al soltar un modelo de la lista sobre el lienzo.
// Calcula la posición exacta donde cae teniendo en cuenta el zoom y la posición de la cámara.
const onDrop = (event: DragEvent) => {
  const modelId = event.dataTransfer?.getData('modelId');
  if (modelId) {
    const model = availableModels.value.find(m => m.id === modelId);
    if (model) {
      const rect = canvasRef.value?.getBoundingClientRect();
      let dropX = 0;
      let dropY = 0;
      
      if (rect) {
        dropX = (event.clientX - rect.left - panX.value) / zoomLevel.value;
        dropY = (event.clientY - rect.top - panY.value) / zoomLevel.value;
      }

      canvasNodes.value.push({
        ...model,
        instanceId: Date.now() + Math.random(),
        x: dropX,
        y: dropY
      });
      isDirty.value = true;
    }
  }
};

// Se ejecuta al hacer clic en el FONDO VACÍO del lienzo.
// Deselecciona el nodo actual (cierra el panel derecho) y prepara la cámara para moverse.
const onCanvasMouseDown = (event: MouseEvent) => {
  selectedNode.value = null; 
  isPanning = true;
  startPanX = event.clientX - panX.value;
  startPanY = event.clientY - panY.value;
};

// Se ejecuta al hacer clic SOBRE UN NODO que ya está en el lienzo.
// Lo selecciona y calcula de dónde lo hemos agarrado para moverlo fluidamente.
const onNodeMouseDown = (node: any, event: MouseEvent) => {
  activeDragNode = node;
  selectNode(node);
  
  const rect = canvasRef.value?.getBoundingClientRect();
  if (rect) {
    const mouseX = event.clientX - rect.left - panX.value;
    const mouseY = event.clientY - rect.top - panY.value;
    offsetX = (mouseX / zoomLevel.value) - node.x;
    offsetY = (mouseY / zoomLevel.value) - node.y;
  }
};

// Se ejecuta constantemente mientras movemos el ratón por encima del lienzo.
// Si tenemos un nodo agarrado, lo mueve. Si estamos agarrando el fondo, mueve la cámara.
const onCanvasMouseMove = (event: MouseEvent) => {
  if (activeDragNode) {
    const rect = canvasRef.value?.getBoundingClientRect();
    if (rect) {
      const mouseX = event.clientX - rect.left - panX.value;
      const mouseY = event.clientY - rect.top - panY.value;
      activeDragNode.x = (mouseX / zoomLevel.value) - offsetX;
      activeDragNode.y = (mouseY / zoomLevel.value) - offsetY;
      isDirty.value = true;
    }
  } else if (isPanning) {
    panX.value = event.clientX - startPanX;
    panY.value = event.clientY - startPanY;
  }
};

// Se ejecuta al soltar el botón del ratón.
// Detiene cualquier movimiento de nodo o de cámara que estuviéramos haciendo.
const onCanvasMouseUp = () => {
  activeDragNode = null;
  isPanning = false;
};

// Función para eliminar el nodo seleccionado del lienzo
const deleteSelectedNode = () => {
  if (selectedNode.value) {
    // Filtramos la lista para quitar el nodo que coincida con el instanceId seleccionado
    canvasNodes.value = canvasNodes.value.filter(
      node => node.instanceId !== selectedNode.value.instanceId
    );
    // Limpiamos la selección y cerramos el panel lateral
    selectedNode.value = null;
    isDirty.value = true;
  }
};

// Escuchador de teclado
const handleKeyDown = (event: KeyboardEvent) => {
  // Verificamos si la tecla es Delete o Backspace (Suprimir)
  if (event.key === 'Delete' || event.key === 'Backspace') {
    // Opcional: Evitar que borre si estás escribiendo en el título o en un input
    if ((event.target as HTMLElement).tagName !== 'INPUT' && 
        !(event.target as HTMLElement).isContentEditable) {
      deleteSelectedNode();
    }
  }
};

// Registramos el evento al montar el componente
onMounted(() => {
  window.addEventListener('keydown', handleKeyDown);
});

// Limpiamos el evento al destruir el componente para evitar fugas de memoria
onUnmounted(() => {
  window.removeEventListener('keydown', handleKeyDown);
});

// Se ejecuta al hacer clic en el botón de ayuda (el que no sabemos para qué sirve).
const handleHelpAlert = () => {
  window.alert('Preguntar para qué sirvo :)');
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
            ref="canvasRef"
            @dragover.prevent 
            @drop="onDrop"
            @mousedown.self="onCanvasMouseDown" 
            @mousemove="onCanvasMouseMove"
            @mouseup="onCanvasMouseUp"
            @mouseleave="onCanvasMouseUp"
          >
            <div class="canvas-controls">
              <button @click="handleHelpAlert">
                <img src="/public/actions/BotonQueNoSeQueHace.svg" alt="Preguntar @Chicas Indra">
              </button>
              <div class="search-wrapper">
                <button class="search-icon" @click="showSearch = !showSearch">
                  <img src="/public/Search.svg" alt="Search">
                </button>
                <input v-if="showSearch" v-model="canvasSearchQuery" type="text" placeholder="Find model..." class="canvas-search-input"/>
              </div>
              <button @click="zoomIn">+</button>
              <button @click="zoomOut">-</button>
              <button @click="toggleFullscreen">⛶</button>
            </div>

            <div 
              class="canvas-content" 
              :style="{ transform: `translate(${panX}px, ${panY}px) scale(${zoomLevel})` }"
            >
              <div 
                v-for="node in canvasNodes" 
                :key="node.instanceId"
                class="canvas-node"
                :class="{ 
                  'node-active': selectedNode?.instanceId === node.instanceId,
                  'node-dimmed': isNodeDimmed(node.name)
                }"
                :style="{ top: node.y + 'px', left: node.x + 'px' }"
                @mousedown.stop="onNodeMouseDown(node, $event)"
              >
                {{ node.name }}
              </div>
            </div>
            
            <div v-if="canvasNodes.length === 0" class="empty-canvas-text">
              Drop models here...
            </div>
          </div>
        </div> </div> <aside v-if="selectedNode" class="side-panel">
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

/* --- parte de abajo --- */

.canvas-box {
  flex-grow: 1; /* Le dice a la caja que crezca y ocupe todo el espacio que sobra */
  display: flex;
  flex-direction: column;
  min-height: 400px; /* Le damos una altura mínima por si acaso */
}
/* Cuando entra en Fullscreen, le ponemos fondo blanco para que no se vea negro */
.canvas-area:fullscreen {
  background: #F8FAFB;
  padding: 24px;
}
.canvas-area {
  position: relative;
  flex-grow: 1;
  background: #F8FAFB;
  overflow: hidden; 
  border-bottom-left-radius: 8px;
  border-bottom-right-radius: 8px;
  cursor: grab; /* Indica que se puede agarrar el fondo */
}

.canvas-area:active {
  cursor: grabbing; /* Cambia a mano cerrada al arrastrar */
}

.canvas-area:fullscreen {
  background: #F8FAFB;
  padding: 24px;
}

.canvas-content {
  width: 100%;
  height: 100%;
  transform-origin: 0 0; /* Muy importante para que el zoom + cámara funcionen bien juntos */
}

/* --- CONTROLES Y BUSCADOR --- */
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
  background: none; 
  border: none; 
  border-bottom: 1px solid #E2E8F0;
  padding: 8px 12px; 
  cursor: pointer; 
  color: #475569;
  font-weight: bold;
  font-size: 14px;
}
.canvas-controls button:last-child { border-bottom: none; }
.canvas-controls button:hover { background-color: #F1F5F9; }

/* Buscador desplegable */
.search-wrapper {
  position: relative;
  border-bottom: 1px solid #E2E8F0;
}
.search-wrapper button { border-bottom: none; }
.search-wrapper img { width: 14px; height: 14px; opacity: 0.7; }

.canvas-search-input {
  position: absolute;
  left: 100%; /* Aparece a la derecha del botón */
  top: 0;
  margin-left: 8px;
  padding: 8px 12px;
  border: 1px solid #0F92A3;
  border-radius: 4px;
  outline: none;
  font-size: 12px;
  width: 150px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

/* --- ESTILOS DE LOS NODOS --- */
.canvas-node {
  position: absolute;
  background: white;
  border: 1px solid #94A3B8;
  padding: 8px 16px;
  border-radius: 4px;
  font-size: 12px;
  color: #1E293B;
  cursor: grab; /* Cursor de mano abierta */
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
  transform: translate(-50%, -50%);
  user-select: none; /* Evita seleccionar el texto al arrastrar */
  transition: opacity 0.2s, box-shadow 0.2s;
}

.canvas-node:active { cursor: grabbing; } /* Cursor de puño cerrado al arrastrar */

.canvas-node.node-active { 
  border-color: #0F92A3; 
  box-shadow: 0 0 0 2px rgba(15, 146, 163, 0.2); 
  z-index: 5; /* Se pone por encima de los demás al hacer clic */
}

/* Efecto de atenuación cuando buscas un nodo */
.canvas-node.node-dimmed {
  opacity: 0.2;
  pointer-events: none; /* No se pueden clicar los que no coinciden */
}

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