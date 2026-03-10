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

// 1. Añadimos defineEmits para crear un evento personalizado
const emit = defineEmits(['seleccionar']);

const statusClass = computed(() => {
  const status = props.pipeline.pipeline_status.toLowerCase();
  if (status === 'validated') return 'status-validated';
  if (status === 'tested') return 'status-tested';
  if (status === 'planned') return 'status-planned';
  if (status === 'archived') return 'status-archived';
  return 'status-default';
});

const modelsList = computed(() => {
  if (!props.pipeline.pipeline_nodes) return [];
  return props.pipeline.pipeline_nodes.map((node: any) => {
    const version = node.model_version ? `v${node.model_version.split('.')[0]}` : '';
    const name = node.node_type.replace('_', '');
    return `${name}-${version}`;
  }).slice(0, 4);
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
          {{ pipeline.pipeline_execution_mode.replace('_', ' ') }}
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
          {{ pipeline.pipeline_status.charAt(0).toUpperCase() + pipeline.pipeline_status.slice(1) }}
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
      <p class="summary-text">{{ pipeline.results_summary }}</p>
    </div>

    <div class="card-dag">
      <div class="dag-circle"></div>
      <div class="dag-step" v-for="node in pipeline.pipeline_nodes.slice(0, 3)" :key="node.node_id">
        <span class="dag-arrow">→</span>
        <div class="dag-box">{{ node.node_name }}</div>
      </div>
      <div class="dag-step" v-if="pipeline.pipeline_nodes.length > 3">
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
  display: flex;
  flex-direction: column;
  gap: 16px;
  font-family: 'Roboto', sans-serif;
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
  padding-top: 10px;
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
  margin: 0 4px;
  font-size: 14px;
}

.dag-box {
  border: 1px solid #94A3B8;
  border-radius: 4px;
  padding: 4px 8px;
  font-size: 11px;
  color: #475569;
  white-space: nowrap;
  text-overflow: ellipsis;
  overflow: hidden;
  max-width: 100px;
}

.dag-more {
  padding: 4px;
  min-width: 24px;
  text-align: center;
}
</style>