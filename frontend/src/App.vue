<template>
  <div id="app" class="app-container">
    <AppHeader />
    <div class="main-content">
      <MazeView />
    </div>
  </div>
</template>

<script setup lang="ts">
import AppHeader from './components/Layout/AppHeader.vue'
import MazeView from './views/MazeView.vue'
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html, body, #app {
  width: 100%;
  height: 100%;
  overflow: hidden;
}

.app-container {
  display: flex;
  flex-direction: column;
  height: 100%;
  background-color: #f5f7fa;
}

.main-content {
  flex: 1;
  overflow: hidden;
}
</style>
