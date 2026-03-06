<script setup lang="ts">
import { ref } from 'vue';

const emit = defineEmits<{
  (e: 'close'): void
}>();

const isDragging = ref(false);
const fileError = ref('');
const selectedFile = ref<File | null>(null);
const MAX_SIZE_MB = 10;

// Eventos Drag & Drop
const onDragOver = (e: DragEvent) => {
  e.preventDefault();
  isDragging.value = true;
};

const onDragLeave = () => {
  isDragging.value = false;
};

const onDrop = (e: DragEvent) => {
  e.preventDefault();
  isDragging.value = false;
  if (e.dataTransfer?.files?.length) validateAndSetFile(e.dataTransfer.files[0]);
};

const onFileSelect = (e: Event) => {
  const target = e.target as HTMLInputElement;
  if (target.files?.length) validateAndSetFile(target.files[0]);
};

const validateAndSetFile = (file: File) => {
  fileError.value = '';
  const validExtensions = ['.json', '.xml'];
  const fileName = file.name.toLowerCase();
  
  if (!validExtensions.some(ext => fileName.endsWith(ext)) && 
      !['application/json', 'text/xml'].includes(file.type)) {
    fileError.value = 'Formato no soportado. Solo .json o .xml';
    return;
  }

  if (file.size > MAX_SIZE_MB * 1024 * 1024) {
    fileError.value = `El archivo excede ${MAX_SIZE_MB}MB`;
    return;
  }
  selectedFile.value = file;
};

const handleSave = () => {
  if (selectedFile.value) {
    console.log('Guardando:', selectedFile.value.name);
    emit('close');
  }
};
</script>

<template>
  <div :class="$style.modalOverlay" @click.self="$emit('close')">
    <div :class="$style.modalCard">
      
      <div :class="$style.modalHeader">
        <h3>Import pipeline</h3>
        <button :class="$style.closeBtn" @click="$emit('close')">✕</button>
      </div>

      <div :class="$style.modalBody">
        <p :class="$style.modalDescription">
          Drag & drop a compatible file with one of the following extensions: <strong>.json .xml</strong>.
        </p>

        <div 
          :class="[$style.dropZone, isDragging ? $style.dropZoneActive : '']"
          @dragover="onDragOver"
          @dragleave="onDragLeave"
          @drop="onDrop"
        >
          <div v-if="!selectedFile" :class="$style.dropZoneContent">
             <img src="/Upload.svg" :class="$style.iconUpload" alt="Upload Icon" />
             <span style="font-weight: 700;">Drag & Drop</span>
             <span style="font-size: 12px; color: #888;">File limit is {{ MAX_SIZE_MB }} MB</span>
             <span style="font-size: 10px; color: #666;">.JSON, .XML</span>
             <span style="font-size: 12px; color: #888;">or</span>
             
             <label :class="$style.browseLabel">
                Browse files
                <input type="file" accept=".json,.xml" @change="onFileSelect" hidden>
             </label>
          </div>

          <div v-else :class="$style.dropZoneContent">
            <div :class="$style.iconUpload"></div>
            <strong>{{ selectedFile.name }}</strong>
            <button @click="selectedFile = null" :class="$style.browseLabel" style="background:none; border:none;">
              Cambiar archivo
            </button>
          </div>
        </div>
        
        <p v-if="fileError" :class="$style.errorMsg">{{ fileError }}</p>
      </div>

      <div :class="$style.modalFooter">
        <button :class="$style.btnCancel" @click="$emit('close')">Cancel</button>
        <button :class="$style.btnSave" :disabled="!selectedFile" @click="handleSave">Save</button>
      </div>

    </div>
  </div>
</template>

<style module src="./Drag.module.css"></style>