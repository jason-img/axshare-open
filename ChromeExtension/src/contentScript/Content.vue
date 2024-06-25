<template>
  <div class="axshare-root">
    <el-alert title="this is 'pmtoolkit.org - axshare' content page" type="success" />
  </div>
</template>

<script>
import { onMounted } from 'vue'

export default {
  setup() {
    onMounted(() => {
      console.log('this is app.vue')
    })
    return {}
  },
}
</script>

<style scoped>
.axshare-root {
  position: fixed;
  top: 50px;
  width: 50%;
  left: 0;
  right: 0;
  margin: auto;
  z-index: 9999999;
}
</style>
