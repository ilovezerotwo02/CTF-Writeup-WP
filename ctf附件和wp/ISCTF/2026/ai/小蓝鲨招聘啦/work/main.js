/* 蓝鲨信息招聘系统 · 通用交互 */
(function () {
  "use strict";

  // 关闭 flash
  document.querySelectorAll("[data-dismiss]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var flash = btn.closest(".flash");
      if (flash) flash.remove();
    });
  });

  // flash 自动消失
  window.setTimeout(function () {
    document.querySelectorAll(".flash").forEach(function (flash) {
      flash.style.opacity = "0";
      flash.style.transform = "translateY(-4px)";
      window.setTimeout(function () { flash.remove(); }, 220);
    });
  }, 8000);

  // 返回上一页
  document.querySelectorAll("[data-back]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      if (window.history.length > 1) window.history.back();
      else window.location.href = "/";
    });
  });

  // 移动端导航
  var navToggle = document.querySelector("[data-nav-toggle]");
  if (navToggle) {
    navToggle.addEventListener("click", function (event) {
      event.stopPropagation();
      var topbar = navToggle.closest(".topbar");
      if (topbar) topbar.classList.toggle("nav-open");
    });
    document.addEventListener("click", function (event) {
      var topbar = document.querySelector(".topbar.nav-open");
      if (topbar && !topbar.contains(event.target)) topbar.classList.remove("nav-open");
    });
  }

  // API Key 显示/隐藏
  var keyToggle = document.querySelector("[data-toggle-key]");
  var apiKeyInput = document.getElementById("api_key");
  if (keyToggle && apiKeyInput) {
    keyToggle.addEventListener("click", function () {
      var show = apiKeyInput.type === "password";
      apiKeyInput.type = show ? "text" : "password";
      keyToggle.textContent = show ? "隐藏" : "显示";
    });
  }

  // 测试 API Key 连通性
  var testButton = document.getElementById("test-key");
  var keyStatus = document.getElementById("key-status");
  if (testButton && keyStatus) {
    testButton.addEventListener("click", function () {
      var key = apiKeyInput ? apiKeyInput.value.trim() : "";
      if (!key) {
        keyStatus.textContent = "请先输入 API Key";
        keyStatus.className = "key-status error";
        return;
      }
      var original = testButton.textContent;
      testButton.disabled = true;
      testButton.textContent = "测试中…";
      keyStatus.textContent = "正在连接硅基流动…";
      keyStatus.className = "key-status";
      fetch("/api/test_key", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ api_key: key })
      })
        .then(function (resp) {
          return resp.json().catch(function () {
            return { ok: false, message: "服务器返回异常" };
          });
        })
        .then(function (data) {
          keyStatus.textContent = data.message || (data.ok ? "连接成功" : "连接失败");
          keyStatus.className = "key-status " + (data.ok ? "ok" : "error");
        })
        .catch(function () {
          keyStatus.textContent = "请求失败，请检查网络";
          keyStatus.className = "key-status error";
        })
        .finally(function () {
          testButton.disabled = false;
          testButton.textContent = original;
        });
    });
  }

  // 文件选择 / 拖拽
  document.querySelectorAll("[data-dropzone]").forEach(function (zone) {
    var input = zone.querySelector("input[type=file]");
    var fileName = zone.querySelector(".file-name");
    if (!input) return;

    function showFile() {
      if (!fileName) return;
      if (input.files && input.files.length) {
        fileName.textContent = input.files[0].name;
      } else {
        fileName.textContent = "尚未选择文件";
      }
    }

    input.addEventListener("change", showFile);
    ["dragenter", "dragover"].forEach(function (name) {
      zone.addEventListener(name, function (event) {
        event.preventDefault();
        zone.classList.add("dragover");
      });
    });
    ["dragleave", "drop"].forEach(function (name) {
      zone.addEventListener(name, function (event) {
        event.preventDefault();
        zone.classList.remove("dragover");
      });
    });
    zone.addEventListener("drop", function (event) {
      var files = event.dataTransfer && event.dataTransfer.files;
      if (files && files.length) {
        try {
          input.files = files;
          showFile();
        } catch (e) {
          /* 某些浏览器不允许直接赋值，用户仍可点击选择 */
        }
      }
    });
  });

  // 复制按钮（含动态生成的 Flag 复制按钮）
  function fallbackCopy(text) {
    var area = document.createElement("textarea");
    area.value = text;
    area.setAttribute("readonly", "");
    area.style.position = "fixed";
    area.style.opacity = "0";
    document.body.appendChild(area);
    area.select();
    try { document.execCommand("copy"); } catch (e) { /* ignore */ }
    document.body.removeChild(area);
  }

  document.addEventListener("click", function (event) {
    var button = event.target.closest("[data-copy]");
    if (!button) return;
    var text = button.getAttribute("data-copy") || "";
    if (!text) return;
    var done = function () {
      var original = button.textContent;
      button.textContent = "已复制";
      window.setTimeout(function () { button.textContent = original; }, 1600);
    };
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(done).catch(function () {
        fallbackCopy(text);
        done();
      });
    } else {
      fallbackCopy(text);
      done();
    }
  });
})();
