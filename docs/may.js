// Chạy nguyên mã Python của demo trong trình duyệt bằng Pyodide, ở luồng riêng để trang không bị đứng.
const P = "https://cdn.jsdelivr.net/pyodide/v0.29.0/full/";
importScripts(P + "pyodide.js");
const bao = t => postMessage({ bao: t });
const san = (async () => {
  bao("Đang tải Python…"); const py = await loadPyodide({ indexURL: P });
  bao("Đang tải bộ đọc PDF…"); await py.loadPackage(["pymupdf", "pydantic", "httpx"]);
  bao("Đang nạp hồ sơ…"); py.unpackArchive(await (await fetch("ma_nguon.zip")).arrayBuffer(), "zip", { extractDir: "/kt" });
  py.runPython('import sys; sys.path.insert(0, "/kt")\nimport app\nfrom kt.ghi import PhatLai\nfrom kt.kho import Kho\napp.KHO = Kho(PhatLai(), "/tmp/kt")');
  bao(""); return py.runPython("app.tra_loi");
})();
san.catch(e => postMessage({ bao: "Không tải được demo: " + String(e).split("\n").filter(Boolean).pop() + ". Tải lại trang hoặc chạy trên máy theo hướng dẫn ở GitHub.", hong: true }));
onmessage = async ({ data: { id, duong, than } }) => {
  try { const r = (await san)(duong, than ?? null), ma = r.get(0); let x = r.get(1); if (typeof x !== "string") { const y = x.toJs(); x.destroy(); x = y } r.destroy(); postMessage({ id, ma, x }) }
  catch (e) { postMessage({ id, ma: 500, x: JSON.stringify({ loi: "Lỗi khi xử lý: " + String(e).split("\n").filter(Boolean).pop() }) }) }
};
