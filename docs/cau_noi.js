// Thay máy chủ: mọi lời gọi /api và /giay chuyển cho Python đang chạy trong trình duyệt.
(() => {
  const may = new Worker("may.js"), cho = {}; let so = 0;
  const o = document.createElement("div"); o.setAttribute("role", "status"); o.className = "vua"; o.style.fontWeight = "600";
  document.querySelector("header").after(o);
  o.textContent = "Đang tải demo…";
  may.onmessage = ({ data: d }) => { if ("bao" in d) { o.hidden = !d.bao; o.textContent = d.bao + (d.hong || !d.bao ? "" : " Lần đầu mất khoảng nửa phút."); return } cho[d.id](d); delete cho[d.id] };
  const goi = (duong, than) => new Promise(r => { cho[++so] = r; may.postMessage({ id: so, duong, than }) });
  const cu = window.fetch.bind(window), mo = window.open.bind(window);
  window.fetch = async (u, p = {}) => { if (typeof u !== "string" || !u.startsWith("/")) return cu(u, p); const d = await goi(u, p.body); return new Response(d.x, { status: d.ma }) };
  window.open = (u, ...a) => { if (!String(u).startsWith("/giay/")) return mo(u, ...a); const w = mo("", "_blank"); goi(u).then(d => { const b = URL.createObjectURL(new Blob([d.x], { type: d.ma === 200 ? "application/pdf" : "text/plain" })); if (w) w.location = b; else location.href = b }); return w };
})();
