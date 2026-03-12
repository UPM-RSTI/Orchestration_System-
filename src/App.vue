<script setup lang="ts">
import Header from './components/Header.vue';
import Sidebar from './components/Sidebar.vue';
import PipelinesList from './components/PipelinesList.vue';
</script>

<template>
  <div class="app-layout">
    <Sidebar />
    
    <div class="main-wrapper">
      <Header />
      
      <main class="main-content">
        <router-view></router-view>
      </main>
    </div>
  </div>
</template>

<style scoped src="./App.css"></style>