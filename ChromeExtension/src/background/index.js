console.log('background is running')

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  switch (message.type) {
    case 'getDocInfo':
      getDocInfo()
      break
    default:
      console.log('未知消息 -> ' + message)
  }
  // 保持消息通道打开直到sendResponse被调用
  return true
})

function getDocInfo() {
  // 执行脚本，前提是要添加host_permissions
  chrome.tabs.query({
    currentWindow: true,
    active: true,
  }, function(tabs) {
    if (tabs.length > 0) {
      chrome.scripting.executeScript({
        target: { tabId: tabs[0].id },
        func: () => {
          // console.log('window.RP_VERSION =', window.RP_VERSION)
          // console.log('window.PAGE_ID_NAME =', window.PAGE_ID_NAME)
          // console.log('window.PAGE_URL_NAME =', window.PAGE_URL_NAME)
          // console.log('window.SITEMAP_COLLAPSE_VAR_NAME =', window.SITEMAP_COLLAPSE_VAR_NAME)
          // console.log('window =', window)

          // 发送消息回 content script，这里可以访问页面的全局变量
          // RP_VERSION 在resources/scripts/player/axplayer.js中定义的

          // RP 8 没有定义RP_VERSION 变量
          // TODO file:/// 实际是9，获取到的是8
          let rp_version = window.RP_VERSION ? window.RP_VERSION : 8
          // RP 10 axplayer.js 的 RP_VERSION 也是9，所以增加RP 9特有的三个变量以判断
          // TODO axhub.im、导出的本地文件： 实际是9，但是获取到的是10
          if (rp_version === 9 && (!window.PAGE_ID_NAME && !window.PAGE_URL_NAME && !window.SITEMAP_COLLAPSE_VAR_NAME)) {
            rp_version = 10
          }

          window.postMessage(
            {
              type: 'setDocInfo', message: {
                axureVersion: rp_version,
                isPreview: !!window.PREVIEW_INFO,
                isAxshare: !!window.$axure.player.settings.isAxshare,
                isAxShareOpen: !!window.$axure.isAxShareOpen,
                currentNodeUrl: window.currentNodeUrl,
                allNodeUrls: window.allNodeUrls,
                docTitle: window.PREVIEW_INFO ? window.PREVIEW_INFO.fileName : null,
              },
            }, '*')
        },
        world: 'MAIN',
      }).catch(e => console.error('执行脚本失败 ->', e))
    }
  })
}
