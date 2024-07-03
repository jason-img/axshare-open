<script setup lang="js">
// import { onMounted, ref, reactive, onBeforeMount, watch } from 'vue'
import { ElMessage } from 'element-plus'

// pmt server
const pmtServer = 'http://127.0.0.1:8000'  // 'https://axshare.pmtoolkit.org'

function clearStorage() {
  chrome.storage.sync.clear().then(() => {
    ElMessage({
      message: '清除成功',
      type: 'success',
    })
  }).catch(e => {
    console.log('清除失败 ->', e)
    ElMessage({
      message: '清除失败 -> ' + e,
      type: 'error',
    })
  })
}
</script>

<template>
  <main>
    <h3>AxShare Open</h3>
    <div class="calc">
      <button >-</button>
      <label>123</label>
      <button>+</button>
    </div>

    <button @click="clearStorage">Clear Storage</button>
  </main>
</template>

<style scoped>
:root {
  font-family:
    system-ui,
    -apple-system,
    BlinkMacSystemFont,
    'Segoe UI',
    Roboto,
    Oxygen,
    Ubuntu,
    Cantarell,
    'Open Sans',
    'Helvetica Neue',
    sans-serif;

  color-scheme: light dark;
  background-color: #242424;
}

@media (prefers-color-scheme: light) {
  :root {
    background-color: #fafafa;
  }

  a:hover {
    color: #42b983;
  }
}

body {
  min-width: 20rem;
  color-scheme: light dark;
}

main {
  text-align: center;
  padding: 1em;
  margin: 0 auto;
}

h3 {
  color: #42b983;
  text-transform: uppercase;
  font-size: 1.5rem;
  font-weight: 200;
  line-height: 1.2rem;
  margin: 2rem auto;
}

.calc {
  display: flex;
  justify-content: center;
  align-items: center;
  margin: 2rem;

  > button {
    font-size: 1rem;
    padding: 0.5rem 1rem;
    border: 1px solid #42b983;
    border-radius: 0.25rem;
    background-color: transparent;
    color: #42b983;
    cursor: pointer;
    outline: none;

    width: 3rem;
    margin: 0 auto;
  }

  > label {
    font-size: 1.5rem;
    margin: 0 1rem;
  }
}

a {
  font-size: 0.5rem;
  margin: 0.5rem;
  color: #cccccc;
  text-decoration: none;
}
</style>
