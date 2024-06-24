/*
参考：https://blog.csdn.net/qq_44450349/article/details/121536935

注意事项
  1. 在使用scripting时注意需要等页面加载完再注入
  2. 使用函数注入方法时,注入的函数无法接收全局变量,应该使用args 参数定义一下变量
  3. 如果想要在iframe页面也执行的话需要增加：allFrames: true，或者指定iframeID执行
*/

chrome.runtime.onMessage.addListener(() => {
    // 用两个 chrome.runtime.onMessage 监听器
    // 一个监听器立即返回 true 以保持消息端口打开，另一个监听器处理实际的消息和异步操作
    return true
})

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
    if (message.action === "test123") {
        // 在事件tab 执行脚本，前提是要添加host_permissions
        chrome.scripting.executeScript({
            target: {tabId: sender.tab.id},
            func: injectScript
        }).then(r => {
            console.log(r)
        })
        // 注入CSS
        // chrome.scripting.insertCSS
        // 移除CSS
        // chrome.scripting.removeCSS
    }
})

//注入页面执行的函数
function injectScript() {
    // 可以想本地js 一样操作DOM
    let axhub = document.getElementById("axhubSync")
    axhub.style.cssText = "display: none;"
    alert("我是从background 中注入执行的js")
}


/*

// 获取当前窗口所有的tab页面
chrome.tabs.query({
  currentWindow: true
}, function (tabs) {
  // console.log(tabs)
  tabs.forEach(element => {
    // console.log(element.url)
    // 遍历所有tab判断网址
    if (element.url.includes("www.baidu.com")) {
      chrome.tabs.update(element.id, {
        active: true
      }, function () {
        // 向指定网址注入js代码
        chrome.scripting.executeScript({
          target: { tabId: element.id },
          files: ['js/options.js'],
        });
      })
    }
  });
})
// options.js
// alert("我是被注入的js")

// 向当前页面注入css
const css = 'body { background-color: red; }';
chrome.tabs.query({
  currentWindow: true,
  active: true
}, function (tabs) {
  console.log(tabs[0].id)
  chrome.scripting.insertCSS({
    target: { tabId: tabs[0].id },
    css: css,
  });
})

// 使用函数注入方法时,注入的函数无法接收全局变量,应该使用args 参数定义一下变量
const color = "red"
function changeBackgroundColor(backgroundColor) {
  document.body.style.backgroundColor = backgroundColor;
}

chrome.scripting.executeScript({
  target: { tabId: tabId },
  func: changeBackgroundColor,
  args: [color],
});


// 如果想要在iframe页面也执行的话需要增加：allFrames: true
chrome.scripting.executeScript({
  target: { tabId: tabId, allFrames: true },
  files: ['script.js'],
});

// 或者指定iframeID执行
const frameIds = [frameId1, frameId2];
chrome.scripting.executeScript({
  target: { tabId: tabId, frameIds: frameIds },
  files: ['script.js'],
});

*/