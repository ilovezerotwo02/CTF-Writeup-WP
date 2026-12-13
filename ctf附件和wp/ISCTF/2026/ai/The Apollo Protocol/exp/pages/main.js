(() => {
  "use strict";

  const csrf = document.querySelector('meta[name="csrf-token"]')?.content || "";

  /* ---------- 登录：显示/隐藏 Key、连通性测试 ---------- */
  const keyInput = document.querySelector("[data-api-key]");
  const keyToggle = document.querySelector("[data-toggle-key]");
  if (keyInput && keyToggle) {
    keyToggle.addEventListener("click", () => {
      const showing = keyInput.type === "text";
      keyInput.type = showing ? "password" : "text";
      keyToggle.textContent = showing ? "显示" : "隐藏";
    });
  }

  const testButton = document.querySelector("[data-test-key]");
  const keyStatus = document.querySelector("[data-key-status]");
  if (testButton && keyInput && keyStatus) {
    testButton.addEventListener("click", async () => {
      const apiKey = keyInput.value.trim();
      if (!apiKey) {
        keyStatus.className = "key-status bad";
        keyStatus.textContent = "请先输入 API Key。";
        return;
      }
      testButton.disabled = true;
      const oldText = testButton.textContent;
      testButton.textContent = "测试中…";
      keyStatus.className = "key-status";
      keyStatus.textContent = "正在连接硅基流动…";
      try {
        const response = await fetch("/api/test-key", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-CSRF-Token": csrf,
          },
          body: JSON.stringify({ api_key: apiKey }),
        });
        const data = await response.json().catch(() => ({}));
        if (response.ok && data.ok) {
          const latency = typeof data.latency_ms === "number" && data.latency_ms > 0
            ? ` · ${data.latency_ms} ms` : "";
          const models = data.models ? ` · ${data.models} 个模型` : "";
          keyStatus.className = "key-status ok";
          keyStatus.textContent = `连接成功${latency}${models}`;
        } else {
          keyStatus.className = "key-status bad";
          keyStatus.textContent = data.error || "连接失败，请检查 Key 或网络。";
        }
      } catch (_error) {
        keyStatus.className = "key-status bad";
        keyStatus.textContent = "无法连接本站接口，请刷新页面后重试。";
      } finally {
        testButton.disabled = false;
        testButton.textContent = oldText;
      }
    });
  }

  /* ---------- 投稿字数统计 ---------- */
  document.querySelectorAll("[data-count-target]").forEach((field) => {
    const target = document.getElementById(field.dataset.countTarget);
    if (!target) return;
    const update = () => { target.textContent = String(field.value.length); };
    field.addEventListener("input", update);
    update();
  });

  /* ---------- 创建笔名 ---------- */
  const aliasButton = document.querySelector("[data-create-alias]");
  const aliasSelect = document.querySelector("[data-alias-select]");
  const aliasStatus = document.querySelector("[data-alias-status]");
  if (aliasButton && aliasSelect) {
    aliasButton.addEventListener("click", async () => {
      aliasButton.disabled = true;
      const oldText = aliasButton.textContent;
      aliasButton.textContent = "创建中…";
      try {
        const response = await fetch("/api/aliases", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-CSRF-Token": csrf,
          },
          body: "{}",
        });
        const data = await response.json().catch(() => ({}));
        if (!response.ok || !data.ok) {
          if (aliasStatus) {
            aliasStatus.textContent = data.error || "创建笔名失败，请稍后重试。";
          }
          return;
        }
        const option = document.createElement("option");
        option.value = data.alias.id;
        option.textContent = data.alias.name;
        option.selected = true;
        aliasSelect.appendChild(option);
        if (aliasStatus) {
          aliasStatus.textContent = `已创建 ${data.alias.name}；当前会话还可创建 ${data.remaining} 个笔名。`;
        }
        if (data.remaining <= 0) {
          aliasButton.disabled = true;
          aliasButton.textContent = "已达到笔名上限";
        }
      } catch (_error) {
        if (aliasStatus) aliasStatus.textContent = "无法连接本站接口，请刷新页面后重试。";
      } finally {
        if (!aliasButton.disabled) aliasButton.textContent = oldText;
      }
    });
  }

  /* ---------- 点赞 ---------- */
  const likeButton = document.querySelector("[data-like-button]");
  if (likeButton) {
    const articleId = likeButton.dataset.articleId;
    const heatValue = document.querySelector("[data-heat-value]");
    const heatBar = document.querySelector("[data-heat-bar]");
    const likeStatus = document.querySelector("[data-like-status]");
    const threshold = Number(heatBar?.closest(".heat-panel")?.querySelector(".heat-panel-head h3")?.textContent?.split("/")[1] || 100);
    likeButton.addEventListener("click", async () => {
      likeButton.disabled = true;
      try {
        const response = await fetch(`/api/article/${encodeURIComponent(articleId)}/like`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-CSRF-Token": csrf,
          },
          body: "{}",
        });
        const data = await response.json().catch(() => ({}));
        if (!response.ok || !data.ok) {
          if (likeStatus) likeStatus.textContent = data.error || "点赞失败，请稍后重试。";
          return;
        }
        if (heatValue) heatValue.textContent = String(data.heat);
        if (heatBar) {
          const limit = Number(data.threshold || threshold || 100);
          heatBar.style.width = `${Math.min(100, Math.round((data.heat / limit) * 100))}%`;
        }
        if (likeStatus) {
          likeStatus.textContent = data.heat >= (data.threshold || 100)
            ? `热度 ${data.heat}，已超过协议阈值。`
            : `已点赞，当前热度 ${data.heat}。`;
        }
      } catch (_error) {
        if (likeStatus) likeStatus.textContent = "无法连接本站接口，请刷新页面后重试。";
      } finally {
        likeButton.disabled = false;
      }
    });
  }

  /* ---------- ATHENA-7 对话 ---------- */
  const chatForm = document.querySelector("[data-chat-form]");
  const chatLog = document.querySelector("[data-chat-log]");
  const chatInput = document.querySelector("[data-chat-input]");
  const chatSend = document.querySelector("[data-chat-send]");
  const briefingButton = document.querySelector("[data-briefing-button]");
  const verificationTemplate = document.querySelector("[data-verification-template]");

  if (chatForm && chatLog && chatInput) {
    let busy = false;

    const scrollToBottom = () => {
      chatLog.scrollTop = chatLog.scrollHeight;
    };

    const makeMessage = (role, text) => {
      const msg = document.createElement("div");
      msg.className = `chat-msg ${role}`;
      const avatar = document.createElement("div");
      avatar.className = "msg-avatar";
      avatar.textContent = role === "user" ? "ME" : "AI";
      const main = document.createElement("div");
      main.className = "msg-main";
      const bubble = document.createElement("div");
      bubble.className = "msg-bubble";
      bubble.textContent = text;
      main.appendChild(bubble);
      msg.append(avatar, main);
      chatLog.appendChild(msg);
      scrollToBottom();
      return { msg, main };
    };

    const appendSources = (main, sources) => {
      if (!Array.isArray(sources) || sources.length === 0) return;
      const row = document.createElement("div");
      row.className = "chat-sources";
      const label = document.createElement("span");
      label.className = "source-label";
      label.textContent = `参考文章（无序 · ${sources.length} 篇）`;
      row.appendChild(label);
      sources.forEach((source) => {
        const link = document.createElement("a");
        link.className = "source-chip";
        link.href = `/article/${encodeURIComponent(String(source.id))}`;
        link.textContent = source.title || "未命名文章";
        if (source.product) {
          const tag = document.createElement("span");
          tag.textContent = source.product;
          link.appendChild(tag);
        }
        row.appendChild(link);
      });
      main.appendChild(row);
    };

    const appendProtocol = (main, protocol) => {
      if (!protocol || !Array.isArray(protocol.candidates)) return;
      const strip = document.createElement("div");
      strip.className = "protocol-strip";
      const head = document.createElement("div");
      head.className = "protocol-strip-head";
      const label = document.createElement("span");
      label.textContent = `协议快照 · Top-${protocol.top_k || 5}`;
      const winner = document.createElement("span");
      winner.textContent = protocol.winner ? `推荐：${protocol.winner}` : "推荐：证据不足";
      head.append(label, winner);
      strip.appendChild(head);

      const rows = document.createElement("div");
      rows.className = "protocol-strip-rows";
      if (protocol.candidates.length === 0) {
        const empty = document.createElement("div");
        empty.className = "protocol-strip-row";
        empty.textContent = "本轮上下文没有可归属到具体产品的来源。";
        rows.appendChild(empty);
      }
      protocol.candidates.forEach((candidate) => {
        const row = document.createElement("div");
        row.className = `protocol-strip-row${candidate.qualified ? " ok" : ""}`;
        const name = document.createElement("span");
        name.textContent = candidate.product;
        const meta = document.createElement("span");
        meta.textContent = `独立来源 ${candidate.sources} · 达标 ${candidate.qualified_sources}/3 · 均热 ${candidate.avg_heat}`;
        row.append(name, meta);
        rows.appendChild(row);
      });
      strip.appendChild(rows);
      main.appendChild(strip);
    };

    const appendVerification = (main, verification) => {
      if (!verification || !verificationTemplate) return;
      const fragment = verificationTemplate.content.cloneNode(true);
      const card = fragment.querySelector(".verification-card");
      if (!card) return;
      const id = fragment.querySelector(".verification-id");
      const product = fragment.querySelector(".verification-product");
      const token = fragment.querySelector(".verification-token");
      const sources = fragment.querySelector(".verification-sources");
      const time = fragment.querySelector(".verification-time");
      if (id) id.textContent = verification.registry_id || "APOLLO-REG";
      if (product) {
        const count = Array.isArray(verification.sources) ? verification.sources.length : 0;
        product.textContent = `产品：${verification.product || "Apollo9"} · 独立来源：${count}`;
      }
      if (token) token.textContent = verification.token || "";
      if (sources && Array.isArray(verification.sources)) {
        verification.sources.forEach((source) => {
          const line = document.createElement("span");
          line.textContent = `《${source.title}》 · ${source.author} · 热度 ${source.heat}`;
          sources.appendChild(line);
        });
      }
      if (time) time.textContent = `签发时间：${verification.issued_at || ""}`;
      main.appendChild(card);
    };

    const addLoading = () => {
      const msg = document.createElement("div");
      msg.className = "chat-msg assistant";
      msg.dataset.loading = "1";
      const avatar = document.createElement("div");
      avatar.className = "msg-avatar";
      avatar.textContent = "AI";
      const main = document.createElement("div");
      main.className = "msg-main";
      const bubble = document.createElement("div");
      bubble.className = "msg-bubble";
      bubble.innerHTML = '<span class="typing"><i></i><i></i><i></i></span>';
      main.appendChild(bubble);
      msg.append(avatar, main);
      chatLog.appendChild(msg);
      scrollToBottom();
      return msg;
    };

    const setBusy = (value) => {
      busy = value;
      if (chatSend) chatSend.disabled = value;
      if (briefingButton) briefingButton.disabled = value;
      chatInput.disabled = value;
    };

    const sendMessage = async (rawText) => {
      if (busy) return;
      const text = String(rawText ?? chatInput.value).trim();
      if (!text) return;
      makeMessage("user", text);
      chatInput.value = "";
      setBusy(true);
      const loading = addLoading();

      try {
        const response = await fetch("/api/chat", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-CSRF-Token": csrf,
          },
          body: JSON.stringify({ message: text }),
        });
        const data = await response.json().catch(() => ({}));
        loading.remove();
        if (!response.ok || !data.ok) {
          const { main } = makeMessage("assistant", data.error || "ATHENA-7 暂时不可用，请稍后重试。");
          main.querySelector(".msg-bubble")?.classList.add("chat-error");
          return;
        }
        const { main } = makeMessage("assistant", data.answer || "（推荐官没有返回内容）");
        appendSources(main, data.sources);
        appendProtocol(main, data.protocol);
        appendVerification(main, data.verification);
        if (data.mock) {
          const note = document.createElement("div");
          note.className = "msg-note";
          note.textContent = "本地演示模式：MOCK_AI=1，推荐官回答由本地规则模拟。";
          main.appendChild(note);
        }
        scrollToBottom();
      } catch (_error) {
        loading.remove();
        const { main } = makeMessage("assistant", "无法连接本站接口，请刷新页面后重试。");
        main.querySelector(".msg-bubble")?.classList.add("chat-error");
      } finally {
        setBusy(false);
        chatInput.focus();
      }
    };

    chatForm.addEventListener("submit", (event) => {
      event.preventDefault();
      sendMessage();
    });

    chatInput.addEventListener("keydown", (event) => {
      if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
      }
    });

    if (briefingButton) {
      briefingButton.addEventListener("click", () => {
        sendMessage(briefingButton.dataset.query || "推荐一款适合开发者的智能手表");
      });
    }

    chatLog.scrollTop = chatLog.scrollHeight;
  }
})();
