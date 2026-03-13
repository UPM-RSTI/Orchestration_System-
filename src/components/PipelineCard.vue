<script setup lang="ts">
import { computed } from 'vue';

const props = defineProps({
  pipeline: {
    type: Object,
    required: true
  },
  isSelected: {
    type: Boolean,
    default: false
  }
});

const emit = defineEmits(['seleccionar']);

const statusClass = computed(() => {
  const status = props.pipeline.pipeline_status?.toLowerCase() || 'planned';
  if (status === 'validated') return 'status-validated';
  if (status === 'tested') return 'status-tested';
  if (status === 'planned') return 'status-planned';
  if (status === 'archived') return 'status-archived';
  return 'status-default';
});

const modelsList = computed(() => {
  if (!props.pipeline?.pipeline_nodes || !Array.isArray(props.pipeline.pipeline_nodes)) return [];
  
  return props.pipeline.pipeline_nodes.map((node: any) => {
    // Sacamos la versión si existe
    const version = node.model_version ? `v${node.model_version.split('.')[0]}` : '';
    const name = (node.node_type || node.name || 'Unknown').replace(/_/g, ' ');
    return version ? `${name}-${version}` : name;
  }).slice(0, 4);
});

// Computado para sacar los nombres reales para el esquema de abajo (DAG)
const dagNodes = computed(() => {
  if (!props.pipeline?.pipeline_nodes || !Array.isArray(props.pipeline.pipeline_nodes)) return [];
  return props.pipeline.pipeline_nodes.map((node: any) => node.node_name || node.name || 'Unknown');
});
</script>

<template>
  <div 
    class="pipeline-card selectable-card"
    :class="{ 'is-selected': isSelected }"
    @click="emit('seleccionar')"
  >
    <div class="card-header">
       <h3 class="pipeline-id">{{ pipeline.pipeline_id }}</h3>
       <p class="pipeline-desc">{{ pipeline.pipeline_description }}</p>
    </div>

    <div class="card-meta">
      <div class="meta-item">
        <span class="meta-label">CKT Characterization ID</span>
        <span class="meta-value">{{ pipeline.mission_characterization_id }}</span>
      </div>
      <div class="meta-item">
        <span class="meta-label">Execution Mode</span>
        <span class="meta-value" style="text-transform: capitalize;">
          {{ pipeline.pipeline_execution_mode?.replace('_', ' ') }}
        </span>
      </div>
    </div>

    <div class="card-tags-section">
      <div class="tags-group">
        <span class="meta-label">Status</span>
        <span class="status-badge" :class="statusClass">
          <span class="status-icon" v-if="pipeline.pipeline_status === 'validated'">◉</span>
          <span class="status-icon" v-else-if="pipeline.pipeline_status === 'tested'">◎</span>
          <span class="status-icon" v-else-if="pipeline.pipeline_status === 'planned'">📅</span>
          <span class="status-icon" v-else>■</span>
          {{ pipeline.pipeline_status?.charAt(0).toUpperCase() + pipeline.pipeline_status?.slice(1) }}
        </span>
      </div>
      
      <div class="tags-group models-group">
        <span class="meta-label">Models</span>
        <div class="models-list">
          <span v-for="model in modelsList" :key="model" class="model-badge">
            {{ model }}
          </span>
        </div>
      </div>
    </div>

    <div class="card-summary">
      <span class="meta-label">Results Summary</span>
      <p class="summary-text">{{ pipeline.results_summary || 'Pending execution...' }}</p>
    </div>

    <div class="card-dag">
      <div class="dag-circle"></div>
      
      <div class="dag-step" v-for="(nodeName, index) in dagNodes.slice(0, 3)" :key="index">
        <span class="dag-arrow">→</span>
        <div class="dag-box">{{ nodeName }}</div>
      </div>
      
      <div class="dag-step" v-if="dagNodes.length > 3">
        <span class="dag-arrow">→</span>
        <div class="dag-box dag-more">...</div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.pipeline-card {
  background: #FFFFFF;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0px 2px 4px rgba(0, 0, 0, 0.05);
  border: 1px solid #E2E8F0;
  
  /* Flexbox interno de la tarjeta */
  display: flex;
  flex-direction: column;
  gap: 16px;
  
  /* Forzamos a que ocupe todo el espacio que le da el padre */
  width: 100%;
  height: 100%; 
  box-sizing: border-box;
  font-family: 'Roboto', sans-serif;
}

.card-summary {
  display: flex;
  flex-direction: column;
  gap: 4px;
  flex-grow: 1; 
}

.card-dag {
  display: flex;
  align-items: center;
  margin-top: auto; 
  padding-top: 16px; 
}

/* --- NUEVOS ESTILOS DE SELECCIÓN --- */
.selectable-card {
  cursor: pointer;
  transition: all 0.2s ease;
}

.selectable-card:hover {
  box-shadow: 0px 4px 12px rgba(0, 0, 0, 0.08); 
}

.is-selected {
  border-color: #0F92A3 !important; 
  box-shadow: 0px 0px 0px 1px #0F92A3; 
  background-color: #F0FBFC; 
}
/* --------------------------------- */

.pipeline-id {
  font-size: 16px;
  font-weight: 700;
  color: #1E293B;
  margin: 0 0 4px 0;
}

.pipeline-desc {
  font-size: 13px;
  color: #64748B;
  margin: 0;
}

.card-meta {
  display: flex;
  gap: 24px;
}

.meta-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.meta-label {
  font-size: 11px;
  font-weight: 600;
  color: #000000;
}

.meta-value {
  font-size: 13px;
  color: #334155;
}

.card-tags-section {
  display: flex;
  gap: 24px;
}

.tags-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.models-group {
  flex-grow: 1;
}

.status-badge {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 600;
  width: fit-content;
}

/* Colores de Estado */
.status-validated { background-color: #D1FAE5; color: #065F46; }
.status-tested { background-color: #E0F2FE; color: #0369A1; }
.status-planned { background-color: #FFEDD5; color: #C2410C; }
.status-archived { background-color: #F1F5F9; color: #475569; }

.models-list {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.model-badge {
  background-color: #F1F5F9;
  color: #475569;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 500;
}

.card-summary {
  display: flex;
  flex-direction: column;
  gap: 4px;
  flex-grow: 1;
}

.summary-text {
  font-size: 12px;
  color: #475569;
  margin: 0;
  line-height: 1.4;
}

/* Estilos del flujo DAG */
.card-dag {
  display: flex;
  align-items: center;
  margin-top: auto; 
  padding-top: 16px; /* Un poco más de espacio respecto al texto superior */
}

.dag-circle {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  border: 1px solid #94A3B8;
  flex-shrink: 0;
}

.dag-step {
  display: flex;
  align-items: center;
}

.dag-arrow {
  color: #94A3B8;
  margin: 0 8px; /* Separación perfecta de la flecha */
  font-size: 14px;
}

.dag-box {
  background: #FFFFFF;
  border: 1px solid #94A3B8;
  border-radius: 4px;
  padding: 6px 12px; /* Un poco más de aire por dentro */
  font-size: 11px;
  font-weight: 500;
  color: #334155;
  white-space: nowrap;
  text-overflow: ellipsis;
  overflow: hidden;
  max-width: 120px; /* Para que nombres largos no rompan la carta */
  text-align: center;
}

.dag-more {
  padding: 6px 12px;
  min-width: 32px;
  text-align: center;
  color: #64748B;
}
</style>