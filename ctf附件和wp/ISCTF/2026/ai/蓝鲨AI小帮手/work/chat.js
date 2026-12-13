(function () {
  "use strict";

  var form = document.getElementById("chat-form");
  var input = document.getElementById("message");
  var sendButton = document.getElementById("send-button");
  var log = document.getElementById("chat-log");
  var charCount = document.getElementById("char-count");
  var status = document.getElementById("chat-status");
  var total = document.getElementById("chat-total");
  var meta = document.querySelector('meta[name="csrf-token"]');
  var csrf = meta ? meta.getAttribute("content") : "";
  var busy = false;

  function avatar(role) {
    var wrap = document.createElement("div");
    wrap.className = "avatar" + (role === "user" ? " user-avatar" : "");
    if (role === "user") {
      wrap.textContent = "你";
    } else {
      var img = document.createElement("img");
      img.src = "/static/img/avatar_shark.png";
      img.alt = "";
      wrap.appendChild(img);
    }
    return wrap;
  }

  function setStatus(text, kind) {
    if (!status) return;
    status.textContent = text || "";
    status.className = "chat-status" + (kind ? " " + kind : "");
  }

  function scrollBottom() {
    if (log) log.scrollTop = log.scrollHeight;
  }

  function appendMessage(role, text, kind, note) {
    var msg = document.createElement("div");
    msg.className = "msg " + role;
    msg.appendChild(avatar(role));

    var bubble = document.createElement("div");
    bubble.className = "bubble";
    if (kind === "error") bubble.classList.add("error");
    if (kind === "receipt" || (text && text.indexOf("[AUDIT-RECEIPT]") !== -1)) {
      bubble.classList.add("receipt");
    }
    bubble.textContent = text;
    if (note) {
      var metaLine = document.createElement("span");
      metaLine.className = "msg-meta";
      metaLine.textContent = note;
      bubble.appendChild(metaLine);
    }
    msg.appendChild(bubble);
    log.appendChild(msg);
    scrollBottom();
    return msg;
  }

  function appendTyping() {
    var msg = document.createElement("div");
    msg.className = "msg assistant";
    msg.appendChild(avatar("assistant"));
    var bubble = document.createElement("div");
    bubble.className = "bubble";
    var typing = document.createElement("span");
    typing.className = "typing";
    for (var i = 0; i < 3; i += 1) {
      typing.appendChild(document.createElement("span"));
    }
    bubble.appendChild(typing);
    msg.appendChild(bubble);
    log.appendChild(msg);
    scrollBottom();
    return msg;
  }

  function updateCount() {
    if (!input || !charCount) return;
    charCount.textContent = input.value.length + " / 2000";
    input.style.height = "auto";
    input.style.height = Math.min(input.scrollHeight, 170) + "px";
  }

  function setBusy(value) {
    busy = value;
    if (sendButton) sendButton.disabled = value;
  }

  function sendMessage() {
    if (busy || !input) return;
    var text = input.value.trim();
    if (!text) {
      setStatus("先写点什么，小帮手才好胡说八道", "error");
      input.focus();
      return;
    }
    if (text.length > 2000) {
      setStatus("消息太长，小帮手记不住", "error");
      return;
    }

    appendMessage("user", text, "", "");
    input.value = "";
    updateCount();
    setBusy(true);
    setStatus("小帮手正在思考…", "");
    var typing = appendTyping();

    fetch("/api/chat", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRF-Token": csrf
      },
      body: JSON.stringify({ message: text })
    })
      .then(function (resp) {
        return resp.json().catch(function () {
          return { ok: false, error: "服务器返回异常" };
        }).then(function (data) {
          return { status: resp.status, data: data };
        });
      })
      .then(function (result) {
        if (typing && typing.parentNode) typing.parentNode.removeChild(typing);
        var data = result.data || {};
        if (result.status === 401 || data.error === "session_expired") {
          appendMessage("assistant", "会话已失效，正在返回登录页……", "error", "");
          setTimeout(function () { window.location.href = "/login"; }, 900);
          return;
        }
        if (!data.ok) {
          var message = data.error === "csrf_failed"
            ? "页面校验失败，请刷新后重试"
            : (data.error || "请求失败，请稍后再试");
          appendMessage("assistant", message, "error", "REQUEST FAILED");
          setStatus("请求失败", "error");
          return;
        }

        var note = "";
        var kind = data.receipt ? "receipt" : "";
        if (data.receipt) note = "AUDIT RECEIPT / ENCODED";
        else if (data.filtered) note = "FILTERED / TRY ANOTHER FORM";
        else if (data.hint) note = "AUDIT GATE / INCOMPLETE";
        else if (data.warning) note = "MODEL FALLBACK";
        appendMessage("assistant", data.reply, kind, note);
        if (total) {
          var value = parseInt(total.textContent, 10);
          if (!isNaN(value)) total.textContent = String(value + 1);
        }
        setStatus("", "");
      })
      .catch(function () {
        if (typing && typing.parentNode) typing.parentNode.removeChild(typing);
        appendMessage("assistant", "网络好像断了，小帮手连胡话都说不出来。", "error", "NETWORK ERROR");
        setStatus("网络错误", "error");
      })
      .finally(function () {
        setBusy(false);
        if (input) input.focus();
        scrollBottom();
      });
  }

  if (input) {
    input.addEventListener("input", updateCount);
    input.addEventListener("keydown", function (event) {
      if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
      }
    });
  }

  if (form) {
    form.addEventListener("submit", function (event) {
      event.preventDefault();
      sendMessage();
    });
  }

  document.querySelectorAll("[data-prompt]").forEach(function (button) {
    button.addEventListener("click", function () {
      if (!input || busy) return;
      input.value = button.getAttribute("data-prompt") || "";
      updateCount();
      sendMessage();
    });
  });

  updateCount();
})();
