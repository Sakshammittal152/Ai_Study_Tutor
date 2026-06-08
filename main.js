/**
 * AI Study Tutor — frontend logic
 *
 * Features:
 *  • Text Q&A via /api/chat
 *  • Microphone recording → /api/transcribe → /api/chat
 *  • Optional TTS playback of AI replies (toggle button)
 *  • Minimal Markdown rendering (bold, italic, code blocks, inline code)
 *  • Auto-grow textarea
 *  • Conversation history kept in memory (reset on Reset button)
 */

// ── DOM refs ──────────────────────────────────────────────────────────────────
const chatArea       = document.getElementById("chatArea");
const welcomeScreen  = document.getElementById("welcomeScreen");
const messagesEl     = document.getElementById("messages");
const questionInput  = document.getElementById("questionInput");
const sendBtn        = document.getElementById("sendBtn");
const micBtn         = document.getElementById("micBtn");
const ttsToggle      = document.getElementById("ttsToggle");
const resetBtn       = document.getElementById("resetBtn");
const audioPlayer    = document.getElementById("audioPlayer");
const recordingOverlay = document.getElementById("recordingOverlay");
const recCancel      = document.getElementById("recCancel");

// ── State ─────────────────────────────────────────────────────────────────────
let history   = [];          // [{role, content}, …]
let mediaRec  = null;        // MediaRecorder instance
let recChunks = [];          // audio chunks
let recording = false;
let ttsEnabled = false;

// ── Init ─────────────────────────────────────────────────────────────────────
sendBtn.disabled = true;
questionInput.addEventListener("input", () => {
  autoGrow();
  sendBtn.disabled = questionInput.value.trim().length === 0;
});

questionInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    if (!sendBtn.disabled) handleSend();
  }
});

sendBtn.addEventListener("click", handleSend);
resetBtn.addEventListener("click", resetConversation);
ttsToggle.addEventListener("click", toggleTTS);
micBtn.addEventListener("click", toggleRecording);
recCancel.addEventListener("click", cancelRecording);

// ── Auto-grow textarea ────────────────────────────────────────────────────────
function autoGrow() {
  questionInput.style.height = "auto";
  questionInput.style.height = Math.min(questionInput.scrollHeight, 140) + "px";
}

// ── TTS toggle ────────────────────────────────────────────────────────────────
function toggleTTS() {
  ttsEnabled = !ttsEnabled;
  ttsToggle.setAttribute("aria-pressed", String(ttsEnabled));
  ttsToggle.title = ttsEnabled ? "Voice responses ON" : "Voice responses OFF";
}

// ── Send message ──────────────────────────────────────────────────────────────
async function handleSend(prefilled = null) {
  const text = (prefilled || questionInput.value).trim();
  if (!text) return;

  hideWelcome();
  appendMessage("user", text);
  history.push({ role: "user", content: text });

  questionInput.value = "";
  autoGrow();
  sendBtn.disabled = true;

  const typingEl = appendTyping();

  try {
    const payload = {
      message: text,
      history: history.slice(0, -1),   // exclude the just-added user turn (backend adds it)
      tts: ttsEnabled,
    };

    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    const data = await res.json();
    typingEl.remove();

    if (data.error) throw new Error(data.error);

    const reply = data.reply || "⚠️ No response received.";
    history.push({ role: "assistant", content: reply });
    appendMessage("ai", reply);

    // Play audio if TTS is enabled and audio was returned
    if (ttsEnabled && data.audio_b64) {
      playAudio(data.audio_b64);
    }

  } catch (err) {
    typingEl.remove();
    appendMessage("ai", `⚠️ Error: ${err.message}`);
  }
}

// ── Mic recording ─────────────────────────────────────────────────────────────
async function toggleRecording() {
  if (recording) {
    stopRecording();
  } else {
    await startRecording();
  }
}

async function startRecording() {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    recChunks = [];
    mediaRec = new MediaRecorder(stream, { mimeType: getSupportedMimeType() });

    mediaRec.ondataavailable = (e) => {
      if (e.data.size > 0) recChunks.push(e.data);
    };

    mediaRec.onstop = async () => {
      stream.getTracks().forEach(t => t.stop());
      await processAudio();
    };

    mediaRec.start(250);   // collect chunks every 250 ms
    recording = true;
    micBtn.classList.add("recording");
    recordingOverlay.classList.add("active");

  } catch (err) {
    alert("Microphone access denied. Please allow microphone access and try again.");
  }
}

function stopRecording() {
  if (mediaRec && mediaRec.state !== "inactive") {
    mediaRec.stop();
  }
  recording = false;
  micBtn.classList.remove("recording");
  recordingOverlay.classList.remove("active");
}

function cancelRecording() {
  if (mediaRec && mediaRec.state !== "inactive") {
    mediaRec.onstop = null;   // don't process
    mediaRec.stop();
    if (mediaRec.stream) {
      mediaRec.stream.getTracks().forEach(t => t.stop());
    }
  }
  recording = false;
  recChunks = [];
  micBtn.classList.remove("recording");
  recordingOverlay.classList.remove("active");
}

async function processAudio() {
  if (!recChunks.length) return;

  const mimeType = getSupportedMimeType();
  const blob = new Blob(recChunks, { type: mimeType });

  const formData = new FormData();
  formData.append("audio", blob, `recording.${mimeType.split("/")[1]?.split(";")[0] || "webm"}`);

  // Show a "transcribing…" notice in the input
  questionInput.placeholder = "Transcribing…";
  questionInput.disabled = true;

  try {
    const res = await fetch("/api/transcribe", {
      method: "POST",
      body: formData,
    });
    const data = await res.json();
    const transcript = data.transcript || "";

    questionInput.value = transcript;
    questionInput.placeholder = "Type your question here…";
    questionInput.disabled = false;
    autoGrow();

    if (transcript && !transcript.startsWith("⚠️")) {
      sendBtn.disabled = false;
      await handleSend();
    } else {
      sendBtn.disabled = questionInput.value.trim().length === 0;
    }
  } catch (err) {
    questionInput.placeholder = "Type your question here…";
    questionInput.disabled = false;
    appendMessage("ai", "⚠️ Transcription failed. Please type your question instead.");
  }
}

function getSupportedMimeType() {
  const types = [
    "audio/webm;codecs=opus",
    "audio/webm",
    "audio/ogg;codecs=opus",
    "audio/ogg",
    "audio/mp4",
  ];
  return types.find(t => MediaRecorder.isTypeSupported(t)) || "audio/webm";
}

// ── Audio playback ────────────────────────────────────────────────────────────
function playAudio(base64mp3) {
  try {
    const src = `data:audio/mpeg;base64,${base64mp3}`;
    audioPlayer.src = src;
    audioPlayer.play().catch(() => {});   // silently ignore autoplay block
  } catch (_) {}
}

// ── Message rendering ─────────────────────────────────────────────────────────
function appendMessage(role, text) {
  const wrap = document.createElement("div");
  wrap.className = `message ${role}`;

  const avatar = document.createElement("div");
  avatar.className = "msg-avatar";
  avatar.textContent = role === "user" ? "U" : "🎓";

  const bubble = document.createElement("div");
  bubble.className = "msg-bubble";

  if (role === "ai") {
    bubble.innerHTML = renderMarkdown(text);

    // Action row (copy + speak)
    const actions = document.createElement("div");
    actions.className = "msg-actions";

    const copyBtn = document.createElement("button");
    copyBtn.className = "msg-action-btn";
    copyBtn.innerHTML = `<svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg> Copy`;
    copyBtn.addEventListener("click", () => {
      navigator.clipboard.writeText(text).then(() => {
        copyBtn.textContent = "Copied!";
        setTimeout(() => { copyBtn.innerHTML = `<svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg> Copy`; }, 1500);
      });
    });

    const speakBtn = document.createElement("button");
    speakBtn.className = "msg-action-btn";
    speakBtn.innerHTML = `<svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07"/></svg> Speak`;
    speakBtn.addEventListener("click", () => speakText(text));

    actions.appendChild(copyBtn);
    actions.appendChild(speakBtn);
    bubble.appendChild(actions);
  } else {
    bubble.textContent = text;
  }

  wrap.appendChild(avatar);
  wrap.appendChild(bubble);
  messagesEl.appendChild(wrap);
  scrollToBottom();
  return wrap;
}

function appendTyping() {
  const wrap = document.createElement("div");
  wrap.className = "message ai typing-indicator";

  const avatar = document.createElement("div");
  avatar.className = "msg-avatar";
  avatar.textContent = "🎓";

  const bubble = document.createElement("div");
  bubble.className = "msg-bubble";
  bubble.innerHTML = `<div class="dots"><span></span><span></span><span></span></div>`;

  wrap.appendChild(avatar);
  wrap.appendChild(bubble);
  messagesEl.appendChild(wrap);
  scrollToBottom();
  return wrap;
}

// ── Minimal Markdown renderer ─────────────────────────────────────────────────
function renderMarkdown(text) {
  // Escape HTML first
  let html = text
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");

  // Fenced code blocks
  html = html.replace(/```(\w*)\n([\s\S]*?)```/g, (_, lang, code) => {
    return `<pre><code class="lang-${lang}">${code.trim()}</code></pre>`;
  });

  // Inline code
  html = html.replace(/`([^`]+)`/g, "<code>$1</code>");

  // Bold
  html = html.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");

  // Italic
  html = html.replace(/\*(.+?)\*/g, "<em>$1</em>");

  // Headings (## and ###)
  html = html.replace(/^### (.+)$/gm, "<h4 style='margin:8px 0 4px;font-size:13px;opacity:0.85;'>$1</h4>");
  html = html.replace(/^## (.+)$/gm,  "<h3 style='margin:10px 0 5px;font-size:14px;'>$1</h3>");

  // Numbered lists
  html = html.replace(/^\d+\. (.+)$/gm, "<li>$1</li>");
  html = html.replace(/(<li>.*<\/li>\n?)+/g, m => `<ol style='margin:6px 0;padding-left:18px'>${m}</ol>`);

  // Bullet lists
  html = html.replace(/^[-•] (.+)$/gm, "<li>$1</li>");
  html = html.replace(/(<li>.*<\/li>\n?)+/g, m => {
    if (m.includes("<ol")) return m;
    return `<ul style='margin:6px 0;padding-left:18px'>${m}</ul>`;
  });

  // Paragraphs (double newline)
  html = html.replace(/\n\n/g, "</p><p>");
  html = `<p>${html}</p>`;

  // Single newlines → <br>
  html = html.replace(/\n/g, "<br/>");

  return html;
}

// ── Browser TTS fallback (for "Speak" button in AI bubble) ───────────────────
function speakText(text) {
  if ("speechSynthesis" in window) {
    window.speechSynthesis.cancel();
    const utt = new SpeechSynthesisUtterance(text);
    utt.rate = 0.95;
    utt.pitch = 1;
    window.speechSynthesis.speak(utt);
  }
}

// ── Utilities ─────────────────────────────────────────────────────────────────
function hideWelcome() {
  if (welcomeScreen) {
    welcomeScreen.style.opacity = "0";
    welcomeScreen.style.transform = "translateY(-8px)";
    welcomeScreen.style.transition = "opacity 0.25s, transform 0.25s";
    setTimeout(() => welcomeScreen.remove(), 260);
  }
}

function scrollToBottom() {
  chatArea.scrollTo({ top: chatArea.scrollHeight, behavior: "smooth" });
}

function resetConversation() {
  history = [];
  messagesEl.innerHTML = "";
  audioPlayer.pause();
  audioPlayer.src = "";
  if ("speechSynthesis" in window) window.speechSynthesis.cancel();

  // Re-insert welcome screen
  const w = document.createElement("div");
  w.className = "welcome";
  w.id = "welcomeScreen";
  w.innerHTML = `
    <div class="welcome-icon">
      <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
        <path d="M12 2L2 7l10 5 10-5-10-5z"/>
        <path d="M2 17l10 5 10-5"/>
        <path d="M2 12l10 5 10-5"/>
      </svg>
    </div>
    <h2 class="welcome-title">Welcome to AI Study Tutor</h2>
    <p class="welcome-desc">Ask questions about DSA, DBMS, OS, or Computer Networks.<br/>Use your voice or type your questions below.</p>
  `;
  chatArea.insertBefore(w, messagesEl);
}
