(function () {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Header + back-to-top
  const header = $(".header"), toTop = $(".to-top");
  const onScroll = () => {
    const y = window.scrollY;
    header && header.classList.toggle("is-scrolled", y > 40 || header.hasAttribute("data-solid"));
    toTop && toTop.classList.toggle("is-on", y > 900);
  };
  onScroll();
  window.addEventListener("scroll", onScroll, { passive: true });
  toTop && toTop.addEventListener("click", () => window.scrollTo({ top: 0, behavior: reduce ? "auto" : "smooth" }));

  // Drawer
  const drawer = $("#drawer");
  const setDrawer = open => { if (!drawer) return; drawer.classList.toggle("is-open", open); drawer.setAttribute("aria-hidden", open ? "false" : "true"); document.body.style.overflow = open ? "hidden" : ""; };
  $$("[data-drawer-open]").forEach(b => b.addEventListener("click", () => setDrawer(true)));
  $$("[data-drawer-close]").forEach(b => b.addEventListener("click", () => setDrawer(false)));

  // Search
  const sp = $("#search-pop");
  const openSearch = () => { sp.classList.add("is-open"); setTimeout(() => $("input", sp).focus(), 40); };
  $$("[data-search-open]").forEach(b => b.addEventListener("click", () => { setDrawer(false); openSearch(); }));
  sp && sp.addEventListener("click", e => { if (e.target === sp) sp.classList.remove("is-open"); });

  // Language toggle: slide the thumb, then navigate
  $$(".lang a").forEach(a => a.addEventListener("click", e => {
    const lang = a.getAttribute("lang");
    const box = a.closest(".lang");
    if (box.dataset.lang === lang) { e.preventDefault(); return; }
    e.preventDefault();
    box.dataset.lang = lang;
    $$("a", box).forEach(x => x.classList.toggle("on", x === a));
    setTimeout(() => { window.location.href = a.href; }, reduce ? 0 : 280);
  }));

  // Hero slideshow (+ "now in the field" card)
  const slides = $$(".hero__slide"), nowImgs = $$(".now__img img"), nowDots = $$(".now__dots button"), nowTitle = $(".now__title");
  let si = 0, timer;
  const show = i => {
    if (!slides.length) return;
    si = (i + slides.length) % slides.length;
    slides.forEach((s, n) => s.classList.toggle("is-on", n === si));
    const k = nowImgs.length ? si % nowImgs.length : 0;
    nowImgs.forEach((s, n) => s.classList.toggle("is-on", n === k));
    nowDots.forEach((s, n) => s.classList.toggle("is-on", n === k));
    if (nowTitle && nowImgs[k]) nowTitle.textContent = nowImgs[k].dataset.title || "";
  };
  const play = () => { clearInterval(timer); if (slides.length > 1 && !reduce) timer = setInterval(() => show(si + 1), 6500); };
  nowDots.forEach((d, n) => d.addEventListener("click", () => { show(n); play(); }));
  show(0); play();

  // Rails
  $$("[data-rail]").forEach(btn => btn.addEventListener("click", () => {
    const rail = document.getElementById(btn.dataset.target);
    if (!rail) return;
    const card = rail.firstElementChild;
    const w = card ? card.getBoundingClientRect().width + 18 : 300;
    rail.scrollBy({ left: Number(btn.dataset.rail) * w * 2, behavior: reduce ? "auto" : "smooth" });
  }));

  // Voices
  const voices = $$(".voice");
  let vi = 0;
  const showVoice = i => { if (!voices.length) return; vi = (i + voices.length) % voices.length; voices.forEach((v, n) => v.classList.toggle("is-on", n === vi)); };
  $$("[data-voice]").forEach(b => b.addEventListener("click", () => showVoice(vi + Number(b.dataset.voice))));

  // Lightbox
  const lb = $("#lightbox"), items = $$("[data-lightbox]");
  let li = 0;
  function showLb(i) { if (!lb || !items.length) return; li = (i + items.length) % items.length; const a = items[li]; $("img", lb).src = a.getAttribute("href"); $("p", lb).textContent = a.dataset.caption || ""; lb.classList.add("is-open"); document.body.style.overflow = "hidden"; }
  function closeLb() { if (lb) { lb.classList.remove("is-open"); document.body.style.overflow = ""; } }
  items.forEach((a, i) => a.addEventListener("click", e => { e.preventDefault(); showLb(i); }));
  if (lb) {
    $(".lb-close", lb).addEventListener("click", closeLb);
    $(".lb-prev", lb).addEventListener("click", () => showLb(li - 1));
    $(".lb-next", lb).addEventListener("click", () => showLb(li + 1));
    lb.addEventListener("click", e => { if (e.target === lb) closeLb(); });
  }

  document.addEventListener("keydown", e => {
    if (e.key === "Escape") { sp && sp.classList.remove("is-open"); setDrawer(false); closeLb(); }
    if (lb && lb.classList.contains("is-open")) { if (e.key === "ArrowRight") showLb(li + 1); if (e.key === "ArrowLeft") showLb(li - 1); }
    if (e.key === "/" && sp && !/input|textarea|select/i.test(document.activeElement.tagName)) { e.preventDefault(); openSearch(); }
  });

  // Count-up numbers
  const toBn = s => document.documentElement.lang === "bn" ? s.replace(/\d/g, d => "০১২৩৪৫৬৭৮৯"[d]) : s;
  const countUp = el => {
    const target = Number(el.dataset.count || 0);
    if (!target || reduce) return;
    const dur = 1800, t0 = performance.now();
    const step = t => {
      const p = Math.min(1, (t - t0) / dur), v = Math.round(target * (1 - Math.pow(1 - p, 3)));
      el.textContent = toBn(v.toLocaleString("en-US"));
      if (p < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  };

  // Scroll reveal
  if ("IntersectionObserver" in window && !reduce) {
    const io = new IntersectionObserver(entries => entries.forEach(en => {
      if (!en.isIntersecting) return;
      en.target.classList.add("is-in");
      $$("[data-count]", en.target).forEach(countUp);
      if (en.target.dataset.count) countUp(en.target);
      io.unobserve(en.target);
    }), { threshold: 0.12, rootMargin: "0px 0px -40px 0px" });
    $$("[data-reveal]").forEach(el => io.observe(el));
  } else {
    $$("[data-reveal]").forEach(el => el.classList.add("is-in"));
  }

  // Toasts
  $$(".toast").forEach((t, i) => setTimeout(() => { t.style.transition = "opacity .5s"; t.style.opacity = "0"; setTimeout(() => t.remove(), 500); }, 5500 + i * 400));

  // Broken image → branded placeholder
  $$("img[data-fallback]").forEach(img => {
    const swap = () => { const ph = document.createElement("div"); ph.className = "ph"; ph.innerHTML = '<img src="' + img.dataset.fallback + '" alt="">'; img.replaceWith(ph); };
    if (img.complete && img.naturalWidth === 0 && img.src) swap(); else img.addEventListener("error", swap, { once: true });
  });
})();
