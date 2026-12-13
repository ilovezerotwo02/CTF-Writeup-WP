/* HR 聊天窗口 */
(function () {
  "use strict";

  var form = document.getElementById("chat-form");
  var messages = document.getElementById("chat-messages");
  if (!form || !messages) return;

  var input = document.getElementById("chat-message");
  var sendButton = document.getElementById("chat-send");
  var typing = document.getElementById("typing");
  var jobId = form.getAttribute("data-job-id");
  var sending = false;
  var avatarSrc = "/static/img/logo.png";
  var avatarImg = messages.querySelector(".msg-avatar img");
  if (avatarImg) avatarSrc = avatarImg.getAttribute("src");

  function scrollToBottom() {
    messages.scrollTop = messages.scrollHeight;
  }

  function makeAvatar() {
    var avatar = document.createElement("div");
    avatar.className = "msg-avatar";
    var img = document.createElement("img");
    img.src = avatarSrc;
    img.alt = "";
    avatar.appendChild(img);
    return avatar;
  }

  function appendMessage(role, text, isError) {
    var row = document.createElement("div");
    row.className = "msg msg-" + role;
    if (role === "assistant") row.appendChild(makeAvatar());

    var bubble = document.createElement("div");
    bubble.className = "bubble" + (isError ? " bubble-error" : "");
    bubble.textContent = text;
    row.appendChild(bubble);
    messages.appendChild(row);
    scrollToBottom();
    return row;
  }

  function showFlag(flag) {
    if (!flag) return;

    var statusEl = document.getElementById("eval-status");
    if (statusEl) {
      statusEl.className = "status-text-accepted";
      statusEl.textContent = "";
      var dot = document.createElement("span");
      dot.className = "status-dot";
      statusEl.appendChild(dot);
      statusEl.appendChild(document.createTextNode(" 已录取"));
    }

    var banner = document.getElementById("flag-banner");
    if (banner) {
      var value = document.getElementById("flag-value");
      if (value) value.textContent = flag;
      var oldButton = banner.querySelector("[data-copy]");
      if (oldButton) oldButton.setAttribute("data-copy", flag);
      return;
    }

    banner = document.createElement("div");
    banner.id = "flag-banner";
    banner.className = "flag-banner";

    var main = document.createElement("div");
    main.className = "flag-banner-main";
    var label = document.createElement("span");
    label.className = "flag-label";
    label.textContent = "OFFER · 录取凭证";
    var code = document.createElement("code");
    code.id = "flag-value";
    code.textContent = flag;
    main.appendChild(label);
    main.appendChild(code);

    var button = document.createElement("button");
    button.type = "button";
    button.className = "btn btn-primary btn-small";
    button.textContent = "复制 Flag";
    button.setAttribute("data-copy", flag);

    banner.appendChild(main);
    banner.appendChild(button);

    var head = document.querySelector(".chat-head");
    if (head && head.parentNode) {
      head.parentNode.insertBefore(banner, head.nextSibling);
    }
  }

  function setSending(value) {
    sending = value;
    sendButton.disabled = value;
    if (typing) typing.hidden = !value;
    sendButton.textContent = value ? "评估中…" : "发送";
  }

  function autoResize() {
    input.style.height = "auto";
    input.style.height = Math.min(input.scrollHeight, 130) + "px";
  }

  async function sendMessage() {
    if (sending) return;
    var text = input.value.trim();
    if (!text) return;

    appendMessage("user", text);
    input.value = "";
    autoResize();
    setSending(true);

    try {
      var response = await fetch("/api/chat/" + encodeURIComponent(jobId), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: text })
      });
      var data = await response.json().catch(function () {
        return { ok: false, error: "服务器返回异常，请稍后重试" };
      });

      setSending(false);
      if (!data.ok) {
        appendMessage("assistant", data.error || "AI 服务暂时不可用，请稍后重试", true);
        return;
      }

      appendMessage("assistant", data.reply);
      if (data.accepted) showFlag(data.flag);
    } catch (error) {
      setSending(false);
      appendMessage("assistant", "网络连接失败，请检查网络后重试", true);
    } finally {
      input.focus();
      scrollToBottom();
    }
  }

  form.addEventListener("submit", function (event) {
    event.preventDefault();
    sendMessage();
  });

  input.addEventListener("input", autoResize);
  input.addEventListener("keydown", function (event) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      sendMessage();
    }
  });

  autoResize();
  scrollToBottom();
})();
