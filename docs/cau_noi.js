// Thay máy chủ: mọi lời gọi /api và /giay chuyển cho Python đang chạy trong trình duyệt.
(() => {
  const may = new Worker("may.js"), cho = {}; let so = 0, buoc = 0;
  const chu = document.getElementById("taichu"), vach = [...document.querySelectorAll(".tien i")];
  may.onmessage = ({ data: d }) => {
    if ("bao" in d) { if (d.bao) { chu.textContent = d.bao; if (d.hong) { chu.style.color = "var(--do)"; vach.forEach(v => v.classList.remove("r")) } else { vach.forEach((v, i) => v.className = i < buoc ? "x" : i === buoc ? "r" : ""); buoc++ } } return }
    cho[d.id](d); delete cho[d.id] };
  const goi = (duong, than) => new Promise(r => { cho[++so] = r; may.postMessage({ id: so, duong, than }) });
  const cu = window.fetch.bind(window), mo = window.open.bind(window);
  window.fetch = async (u, p = {}) => { if (typeof u !== "string" || !u.startsWith("/")) return cu(u, p); const d = await goi(u, p.body); return new Response(d.x, { status: d.ma }) };
  window.open = (u, ...a) => { if (!String(u).startsWith("/giay/")) return mo(u, ...a); const w = mo("", "_blank"); goi(u).then(d => { const b = URL.createObjectURL(new Blob([d.x], { type: d.ma === 200 ? "application/pdf" : "text/plain" })); if (w) w.location = b; else location.href = b }); return w };
})();
