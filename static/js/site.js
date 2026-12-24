(function () {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const LANG = document.documentElement.lang === "bn" ? "bn" : "en";
  const T = (en, bn) => (LANG === "bn" ? bn : en);

  /* ---------- menus ---------- */
  $$(".nav__item").forEach(item => {
    const btn = $(".nav__btn", item);
    let t;
    const open = () => { clearTimeout(t); $$(".nav__item.open").forEach(o => o !== item && o.classList.remove("open")); item.classList.add("open"); btn.setAttribute("aria-expanded", "true"); };
    const close = () => { t = setTimeout(() => { item.classList.remove("open"); btn.setAttribute("aria-expanded", "false"); }, 120); };
    item.addEventListener("mouseenter", open);
    item.addEventListener("mouseleave", close);
    btn.addEventListener("click", e => { e.preventDefault(); item.classList.contains("open") ? item.classList.remove("open") : open(); });
  });
  document.addEventListener("click", e => { if (!e.target.closest(".nav__item")) $$(".nav__item.open").forEach(o => o.classList.remove("open")); });

  const drawer = $("#drawer");
  const setDrawer = on => { if (!drawer) return; drawer.classList.toggle("open", on); document.body.style.overflow = on ? "hidden" : ""; };
  $$("[data-menu]").forEach(b => b.addEventListener("click", () => setDrawer(true)));
  $$("[data-close]").forEach(b => b.addEventListener("click", () => setDrawer(false)));

  /* ---------- text size (A- A A+) ---------- */
  const fsKey = "bbf-fs";
  const applyFs = v => { document.documentElement.style.setProperty("--fs", v); try { localStorage.setItem(fsKey, v); } catch (e) {} };
  try { const v = localStorage.getItem(fsKey); if (v) applyFs(v); } catch (e) {}
  $$("[data-fs]").forEach(b => b.addEventListener("click", () => {
    const cur = parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--fs")) || 1;
    const d = b.dataset.fs;
    applyFs(d === "0" ? 1 : Math.min(1.3, Math.max(.9, +(cur + (+d)).toFixed(2))));
  }));

  /* ---------- Listen: read the page aloud ---------- */
  const synth = window.speechSynthesis;
  const pickVoice = lang => {
    if (!synth) return null;
    const vs = synth.getVoices();
    return vs.find(v => v.lang && v.lang.toLowerCase().startsWith(lang === "bn" ? "bn" : "en")) || null;
  };
  const speak = (text, onend) => {
    if (!synth) { alert(T("Your browser cannot read aloud.", "আপনার ব্রাউজার পড়ে শোনাতে পারে না।")); return; }
    synth.cancel();
    const chunks = text.replace(/\s+/g, " ").match(/[^.!?।]+[.!?।]?/g) || [text];
    chunks.forEach((c, i) => {
      const u = new SpeechSynthesisUtterance(c.trim());
      u.lang = LANG === "bn" ? "bn-BD" : "en-US";
      const v = pickVoice(LANG); if (v) u.voice = v;
      u.rate = .95;
      if (i === chunks.length - 1 && onend) u.onend = onend;
      synth.speak(u);
    });
  };
  window.bbfSpeak = speak;
  $$("[data-listen]").forEach(b => b.addEventListener("click", () => {
    if (synth && synth.speaking) { synth.cancel(); b.classList.remove("on"); return; }
    const main = $(b.dataset.listen || "main");
    const text = $$("h1, h2, h3, p, li, blockquote", main).filter(e => e.offsetParent && !e.closest(".no-read")).map(e => e.innerText).join(". ");
    b.classList.add("on");
    speak(text, () => b.classList.remove("on"));
  }));

  /* ---------- progress bars & counters ---------- */
  const io = "IntersectionObserver" in window ? new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    const el = e.target;
    if (el.dataset.p) el.style.setProperty("--p", el.dataset.p + "%");
    io.unobserve(el);
  }), { threshold: .2 }) : null;
  $$(".progress span[data-p]").forEach(el => io ? io.observe(el) : el.style.setProperty("--p", el.dataset.p + "%"));

  /* ---------- lightbox ---------- */
  const lb = $("#lightbox"), items = $$("[data-lightbox]");
  let li = 0;
  const show = i => { if (!lb || !items.length) return; li = (i + items.length) % items.length; $("img", lb).src = items[li].href; lb.classList.add("open"); };
  items.forEach((a, i) => a.addEventListener("click", e => { e.preventDefault(); show(i); }));
  if (lb) {
    $(".lb-x", lb).onclick = () => lb.classList.remove("open");
    $(".lb-p", lb).onclick = () => show(li - 1);
    $(".lb-n", lb).onclick = () => show(li + 1);
    lb.addEventListener("click", e => { if (e.target === lb) lb.classList.remove("open"); });
  }
  document.addEventListener("keydown", e => {
    if (e.key === "Escape") { setDrawer(false); lb && lb.classList.remove("open"); closeAlok(); }
    if (lb && lb.classList.contains("open")) { if (e.key === "ArrowRight") show(li + 1); if (e.key === "ArrowLeft") show(li - 1); }
  });

  /* ---------- copy ---------- */
  $$("[data-copy]").forEach(b => b.addEventListener("click", () => {
    navigator.clipboard && navigator.clipboard.writeText(b.dataset.copy).then(() => { const o = b.innerHTML; b.textContent = T("Copied", "কপি হয়েছে"); setTimeout(() => b.innerHTML = o, 1500); });
  }));

  /* ---------- quick give amount chips (home etc.) ---------- */
  $$("[data-quick]").forEach(box => {
    const input = $("input[name=amount]", box);
    $$(".amt", box).forEach(b => b.addEventListener("click", () => { $$(".amt", box).forEach(x => x.classList.remove("on")); b.classList.add("on"); input.value = b.dataset.v; }));
  });

  /* ---------- toasts & images ---------- */
  $$(".toast").forEach((t, i) => setTimeout(() => { t.style.transition = "opacity .4s"; t.style.opacity = 0; setTimeout(() => t.remove(), 400); }, 6000 + i * 400));
  $$("img[data-fb]").forEach(img => {
    const swap = () => { const d = document.createElement("div"); d.className = "ph"; d.innerHTML = '<img src="' + img.dataset.fb + '" alt="">'; img.replaceWith(d); };
    if (img.complete && img.naturalWidth === 0 && img.getAttribute("src")) swap(); else img.addEventListener("error", swap, { once: true });
  });
  // partner logos: show the name if a logo cannot load
  $$(".logo img").forEach(img => {
    const swap = () => { const s = document.createElement("span"); s.textContent = img.alt; img.replaceWith(s); };
    if (img.complete && img.naturalWidth === 0) swap(); else img.addEventListener("error", swap, { once: true });
  });

  /* ======================================================================
     ALOK — chat assistant
     ====================================================================== */
  const box = $("#alok");
  const fab = $(".alok-fab");
  function closeAlok() { box && box.classList.remove("open"); }
  if (!box) return;
  const msgs = $(".alok__msgs", box), form = $(".alok__form", box), input = $("input", form);
  const KEY = "alok-history";
  let history = [];
  try { history = JSON.parse(sessionStorage.getItem(KEY) || "[]"); } catch (e) { history = []; }

  const esc = s => s.replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const md = s => {
    let h = esc(s);
    h = h.replace(/\[([^\]]+)\]\(((?:\/|https?:\/\/)[^)\s]+)\)/g, '<a href="$2">$1</a>');
    h = h.replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>");
    const lines = h.split(/\n/), out = []; let inList = false;
    lines.forEach(l => {
      const m = l.match(/^\s*(?:[-*•]|\d+[.)])\s+(.*)/);
      if (m) { if (!inList) { out.push("<ul>"); inList = true; } out.push("<li>" + m[1] + "</li>"); }
      else { if (inList) { out.push("</ul>"); inList = false; } if (l.trim()) out.push("<p>" + l + "</p>"); }
    });
    if (inList) out.push("</ul>");
    return out.join("");
  };
  const add = (role, text, save = true) => {
    const d = document.createElement("div");
    d.className = "msg " + (role === "me" ? "msg--me" : "msg--bot");
    if (role === "me") d.textContent = text;
    else {
      d.innerHTML = md(text);
      const tools = document.createElement("div");
      tools.className = "msg__tools";
      tools.innerHTML = '<button type="button">🔊 ' + T("Listen", "শুনুন") + "</button>";
      tools.firstChild.onclick = () => speak(d.innerText.replace(/🔊.*$/, ""));
      d.appendChild(tools);
    }
    msgs.appendChild(d);
    msgs.scrollTop = msgs.scrollHeight;
    if (save) { history.push({ role: role === "me" ? "user" : "model", text }); history = history.slice(-12); try { sessionStorage.setItem(KEY, JSON.stringify(history)); } catch (e) {} }
  };
  const greet = box.dataset.greet;
  const openAlok = q => {
    box.classList.add("open");
    if (!msgs.children.length) { add("bot", greet, false); history.forEach(h => add(h.role === "user" ? "me" : "bot", h.text, false)); }
    setTimeout(() => input.focus(), 200);
    if (q) ask(q);
  };
  window.openAlok = openAlok;
  fab && fab.addEventListener("click", () => openAlok());
  $$("[data-alok]").forEach(b => b.addEventListener("click", e => { e.preventDefault(); openAlok(b.dataset.alok || ""); }));
  $(".x", box).addEventListener("click", closeAlok);
  $$(".alok__chips .qchip", box).forEach(c => c.addEventListener("click", () => ask(c.textContent.trim())));

  const csrf = () => (document.cookie.match(/csrftoken=([^;]+)/) || [])[1] || (document.querySelector("[name=csrfmiddlewaretoken]") || {}).value || "";
  let busy = false;
  async function ask(q) {
    q = (q || "").trim();
    if (!q || busy) return;
    busy = true;
    add("me", q);
    input.value = "";
    const typing = document.createElement("div");
    typing.className = "msg msg--bot";
    typing.innerHTML = '<span class="typing"><i></i><i></i><i></i></span>';
    msgs.appendChild(typing); msgs.scrollTop = msgs.scrollHeight;
    try {
      const r = await fetch(box.dataset.url, { method: "POST", headers: { "Content-Type": "application/json", "X-CSRFToken": csrf() },
        body: JSON.stringify({ message: q, lang: LANG, history: history.slice(-9, -1) }) });
      const j = await r.json();
      typing.remove();
      add("bot", j.answer || T("Sorry, something went wrong.", "দুঃখিত, কিছু একটা সমস্যা হয়েছে।"));
    } catch (e) {
      typing.remove();
      add("bot", T("I can't connect right now. Please check your internet and try again.", "এখন সংযোগ করা যাচ্ছে না। ইন্টারনেট দেখে আবার চেষ্টা করুন।"), false);
    }
    busy = false;
  }
  form.addEventListener("submit", e => { e.preventDefault(); ask(input.value); });

  // voice input
  const mic = $(".alok__mic", box);
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) { mic.style.display = "none"; }
  else {
    let rec = null;
    mic.addEventListener("click", () => {
      if (rec) { rec.stop(); return; }
      rec = new SR(); rec.lang = LANG === "bn" ? "bn-BD" : "en-US"; rec.interimResults = false;
      mic.classList.add("rec");
      rec.onresult = e => { input.value = e.results[0][0].transcript; ask(input.value); };
      rec.onend = () => { mic.classList.remove("rec"); rec = null; };
      rec.onerror = () => { mic.classList.remove("rec"); rec = null; };
      rec.start();
    });
  }
})();
