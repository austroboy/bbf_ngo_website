/* BBF Connect — home page interactions (dawn slideshow, gift calculator, counters, map, ALOK box). */
(function () {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const bn = document.documentElement.lang === "bn";
  const BN = "০১২৩৪৫৬৭৮৯";
  const fmt = n => { const s = Math.round(n).toLocaleString("en-IN"); return bn ? s.replace(/\d/g, d => BN[d]) : s; };

  // 1 · hero slideshow (slow crossfade; skips broken images; pauses when the tab is hidden)
  const stage = $("[data-slides]");
  if (stage) {
    const slides = $$("img.slide", stage), dots = $$("[data-dots] i");
    slides.forEach((s, n) => s.addEventListener("error", () => { s.dataset.dead = 1; if (dots[n]) dots[n].style.display = "none"; }));
    let i = 0;
    if (slides.length > 1 && !calm) setInterval(() => {
      if (document.hidden || slides.filter(s => !s.dataset.dead).length < 2) return;
      slides[i].classList.remove("on"); dots[i] && dots[i].classList.remove("on");
      do { i = (i + 1) % slides.length; } while (slides[i].dataset.dead);
      slides[i].classList.add("on"); dots[i] && dots[i].classList.add("on");
    }, 6000);
  }

  // 2 · what your gift becomes
  $$("[data-becomes]").forEach(box => {
    const out = $(".becomes__out", box);
    $$(".becomes__amts button", box).forEach(b => b.addEventListener("click", () => {
      $$(".becomes__amts button", box).forEach(x => { x.classList.remove("on"); x.setAttribute("aria-checked", "false"); });
      b.classList.add("on"); b.setAttribute("aria-checked", "true");
      const oa = $("[data-out-amount]", box); if (oa) oa.textContent = "৳" + fmt(+b.dataset.amount);
      $("[data-out-label]", box).textContent = b.dataset.label;
      $("[data-out-for]", box).textContent = b.dataset.for;
      $("[data-out-input]", box).value = b.dataset.amount;
      $("[data-out-option]", box).value = b.dataset.option;
      const src = $(`[data-icon-tpl="${b.dataset.icon}"]`);
      if (src) $("[data-out-icon]", box).innerHTML = src.innerHTML;
      out.classList.remove("swap"); void out.offsetWidth; out.classList.add("swap");
    }));
  });

  // gentle reveal, once per block
  const rv = $$("[data-reveal]");
  if (rv.length && "IntersectionObserver" in window && !calm) {
    const ro = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add("in"); ro.unobserve(e.target); } }), { threshold: .12, rootMargin: "0px 0px -40px 0px" });
    rv.forEach(el => ro.observe(el));
  } else rv.forEach(el => el.classList.add("in"));

  // 3 · count up once when the ledger comes into view
  const nums = $$("[data-count]");
  if (nums.length && "IntersectionObserver" in window && !calm) {
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (!e.isIntersecting) return;
      io.unobserve(e.target);
      const el = e.target, to = +el.dataset.count || 0, t0 = performance.now(), dur = 1400;
      const step = t => { const k = Math.min(1, (t - t0) / dur); el.textContent = fmt(to * (1 - Math.pow(1 - k, 3))); if (k < 1) requestAnimationFrame(step); };
      requestAnimationFrame(step);
    }), { threshold: .4 });
    nums.forEach(n => io.observe(n));
  }

  // 4 · home map
  window.addEventListener("load", () => {
    const el = $("#home-map");
    if (!el || !window.L || !window.BBF_MAP) return;
    const map = L.map(el, { scrollWheelZoom: false, attributionControl: true }).setView([22.35, 91.85], 9);
    L.tileLayer("https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png", { maxZoom: 18, attribution: "© OpenStreetMap © CARTO" }).addTo(map);
    const icon = L.divIcon({ className: "", html: '<span style="display:block;width:20px;height:20px;border-radius:50%;background:#f0a433;border:4px solid #fff;box-shadow:0 0 0 6px rgba(240,164,51,.25),0 6px 14px rgba(0,0,0,.25)"></span>', iconSize: [20, 20], iconAnchor: [10, 10] });
    const esc = s => String(s || "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
    const b = [];
    window.BBF_MAP.forEach(p => { L.marker([p.lat, p.lng], { icon }).addTo(map).bindPopup("<b>" + esc(p.name) + "</b><br><small>" + esc(p.district) + "</small><p style='margin:.4em 0 0'>" + esc(p.text) + "</p>"); b.push([p.lat, p.lng]); });
    if (b.length > 1) map.fitBounds(b, { padding: [36, 36] });
  });

  // 5 · ALOK box on the home page opens the assistant with the question
  $$("[data-alok-form]").forEach(f => f.addEventListener("submit", e => {
    e.preventDefault();
    const q = $("input", f).value.trim();
    if (window.openAlok) window.openAlok(q);
    $("input", f).value = "";
  }));
})();
