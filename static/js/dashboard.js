(function () {
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));

  // Mobile sidebar
  const side = document.querySelector(".side");
  $$("[data-menu]").forEach(b => b.addEventListener("click", () => side.classList.toggle("is-open")));
  document.addEventListener("click", e => { if (side && side.classList.contains("is-open") && !side.contains(e.target) && !e.target.closest("[data-menu]")) side.classList.remove("is-open"); });

  // Rich text editors (Quill) — the original textarea stays the source of truth
  if (window.Quill) {
    $$("textarea[data-rich]").forEach(ta => {
      const holder = document.createElement("div");
      ta.style.display = "none";
      ta.parentNode.insertBefore(holder, ta.nextSibling);
      const q = new Quill(holder, {
        theme: "snow",
        modules: { toolbar: [[{ header: [2, 3, false] }], ["bold", "italic", "underline", "link"], [{ list: "ordered" }, { list: "bullet" }], ["blockquote", "image", "video"], ["clean"]] },
      });
      const v = ta.value.trim();
      if (v) {
        const esc = s => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
        const html = /<\w+[^>]*>/.test(v) ? v : v.split(/\n+/).map(p => "<p>" + esc(p) + "</p>").join("");
        q.clipboard.dangerouslyPasteHTML(html);
      }
      ta.form.addEventListener("submit", () => {
        const html = q.root.innerHTML;
        ta.value = html === "<p><br></p>" ? "" : html;
      });
    });
  }

  // Image previews
  $$("input[type=file][data-preview]").forEach(inp => {
    inp.addEventListener("change", () => {
      const f = inp.files && inp.files[0];
      if (!f) return;
      let img = inp.closest(".f").querySelector("img.preview");
      if (!img) { img = document.createElement("img"); img.className = "preview"; inp.closest(".f").insertBefore(img, inp.closest(".f").querySelector(".file-input")); }
      img.src = URL.createObjectURL(f);
    });
  });

  // Dropzone for multi photo upload
  $$(".dropzone").forEach(dz => {
    const input = dz.querySelector("input[type=file]");
    const label = dz.querySelector("[data-label]");
    ["dragenter", "dragover"].forEach(ev => dz.addEventListener(ev, e => { e.preventDefault(); dz.classList.add("is-over"); }));
    ["dragleave", "drop"].forEach(ev => dz.addEventListener(ev, e => { e.preventDefault(); dz.classList.remove("is-over"); }));
    dz.addEventListener("drop", e => { input.files = e.dataTransfer.files; input.dispatchEvent(new Event("change")); });
    input.addEventListener("change", () => {
      const n = input.files.length;
      label.textContent = n ? n + " photo" + (n > 1 ? "s" : "") + " ready — click Upload" : label.dataset.label;
      dz.closest("form").querySelector("[type=submit]").disabled = !n;
    });
  });

  // Select all rows
  const all = document.querySelector("[data-select-all]");
  if (all) all.addEventListener("change", () => $$("input[name=ids]").forEach(c => (c.checked = all.checked)));
  $$("[data-confirm]").forEach(b => b.addEventListener("click", e => { if (!confirm(b.dataset.confirm)) e.preventDefault(); }));

  // Auto-submit filters
  $$("select[data-autosubmit]").forEach(s => s.addEventListener("change", () => s.form.submit()));

  // Toasts
  $$(".toast").forEach((t, i) => setTimeout(() => { t.style.transition = "opacity .4s"; t.style.opacity = 0; setTimeout(() => t.remove(), 400); }, 4500 + i * 300));
})();
