import { createApp } from 'vue'
import App from './Content.vue'
import ElementPlus from 'element-plus' // vue3 中需使用 ElementPlus
import 'element-plus/dist/index.css'

const div = document.createElement('div')
div.id = 'pmtoolkit-root'
document.body.appendChild(div)
createApp(App)
  // .use(store)
  .use(ElementPlus)
  .mount('#pmtoolkit-root')
