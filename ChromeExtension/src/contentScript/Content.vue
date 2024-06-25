<template>
  <div class="axshare-root">
    <el-alert :style="{display: dialogDisplay}" title="this is 'pmtoolkit.org - axshare' content page" type="success" />
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'

const dialogDisplay = ref('none')

onMounted(() => {
  injectIcon()
})

function injectIcon() {
  let ul = document.getElementById('inspectControlFrameHeader')
  if (ul == null) {
    console.error('inspectControlFrameHeader is null')
    return
  }

  let li = document.createElement('li')
  li.id = 'pmtoolkit-icon-li'
  li.style.cssText = 'font-size: 20px;'
  li.innerHTML = `<a><span id="pmtoolkit-icon-span">
    <svg viewBox="0 0 1024 1024" xmlns="http://www.w3.org/2000/svg" width="16" height="16">
        <path d="M108.544 108.544h808.96v808.96H108.544z" fill="#FFEA00"></path><path d="M516.096 438.272c0-81.92-59.392-108.544-137.216-108.544h-122.88v376.832h59.392V552.96h61.44l86.016 151.552h67.584l-92.16-159.744c47.104-14.336 77.824-49.152 77.824-106.496z m-143.36 67.584h-57.344v-129.024h57.344c55.296 0 83.968 16.384 83.968 61.44s-28.672 67.584-83.968 67.584zM942.08 0H81.92C36.864 0 0 36.864 0 81.92v860.16c0 45.056 36.864 81.92 81.92 81.92h860.16c45.056 0 81.92-36.864 81.92-81.92V81.92c0-45.056-36.864-81.92-81.92-81.92z m20.48 921.6c0 22.528-18.432 40.96-40.96 40.96H102.4c-22.528 0-40.96-18.432-40.96-40.96V102.4c0-22.528 18.432-40.96 40.96-40.96h819.2c22.528 0 40.96 18.432 40.96 40.96v819.2zM706.56 329.728h-114.688v376.832h59.392v-143.36h57.344c81.92 0 141.312-38.912 141.312-120.832 0-83.968-59.392-112.64-143.36-112.64z m-4.096 186.368h-51.2v-139.264h49.152c59.392 0 92.16 16.384 92.16 65.536-2.048 49.152-30.72 73.728-90.112 73.728z" fill=""></path>
    </svg>
</span></a>`

  ul.appendChild(li)

  let span = document.getElementById('pmtoolkit-icon-span')
  // span.addEventListener('mouseenter', onIconMouseEnter)
  // span.addEventListener('mouseleave', onIconMouseLeave)
  span.addEventListener('click', onIconClicked)
}

function onIconClicked() {
  console.log('onIconClicked')
  if (dialogDisplay.value === '') {
    dialogDisplay.value = 'none'
  } else {
    dialogDisplay.value = ''
  }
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
