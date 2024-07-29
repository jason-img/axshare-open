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
          // 发送消息回 content script，这里可以访问页面的全局变量
          window.postMessage(
            {
              type: 'setDocInfo', message: {
                axureVersion: window.RP_VERSION ? window.RP_VERSION: null,
                docTitle: window.PREVIEW_INFO ? window.PREVIEW_INFO.fileName: null,
              },
            }, '*')
        },
        world: 'MAIN',
      }).catch(e => console.error('执行脚本失败 ->', e))
    }
  })
}
