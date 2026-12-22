// Set this after deploying the FastAPI backend, e.g.
// const API_BASE = "https://your-service.onrender.com";
const API_BASE = "http://127.0.0.1:8000";

const $ = (id) => document.getElementById(id);
const money = (value, digits = 2) => new Intl.NumberFormat("id-ID", {
  minimumFractionDigits: digits, maximumFractionDigits: digits
}).format(value);

function setSource(id, status, error) {
  const el = $(id);
  el.textContent = status === "ok" ? "TERHUBUNG" : "TIDAK TERSEDIA";
  el.className = status === "ok" ? "ok" : "error";
  if (error) el.title = error;
}

async function loadMarket() {
  const button = $("refresh");
  button.disabled = true;
  $("connection").textContent = "MENGAMBIL DATA";
  try {
    const response = await fetch(`${API_BASE}/api/market`, { cache: "no-store" });
    if (!response.ok) throw new Error(`API merespons ${response.status}`);
    const data = await response.json();

    $("gold-price").textContent = data.gold_usd_per_troy_ounce == null
      ? "Tidak tersedia" : "$" + money(data.gold_usd_per_troy_ounce);
    $("fx-price").textContent = data.usd_idr == null
      ? "Tidak tersedia" : "Rp " + money(data.usd_idr, 0);
    $("gram-price").textContent = data.estimated_idr_per_gram == null
      ? "Tidak tersedia" : "Rp " + money(data.estimated_idr_per_gram, 0);

    const gold = data.sources?.gold || {};
    const fx = data.sources?.fx || {};
    setSource("gold-source-state", gold.status, gold.error);
    setSource("fx-source-state", fx.status, fx.error);
    $("gold-status").textContent = gold.status === "ok" ? "Sumber spot terhubung" : "Sumber spot bermasalah";
    $("fx-status").textContent = fx.status === "ok" ? `Kurs referensi · ${fx.provider_date || "tanggal tidak tersedia"}` : "Kurs referensi bermasalah";
    $("updated").textContent = "Waktu pemeriksaan: " + new Date(data.as_of).toLocaleString("id-ID");
    $("connection").textContent = (gold.status === "ok" || fx.status === "ok") ? "DATA TERHUBUNG" : "DATA TERBATAS";
    document.querySelector(".pulse").classList.toggle("live", gold.status === "ok" || fx.status === "ok");
  } catch (error) {
    $("connection").textContent = "API BELUM TERHUBUNG";
    $("updated").textContent = error.message + ". Pastikan backend sudah berjalan.";
    $("gold-status").textContent = "Menunggu backend";
    $("fx-status").textContent = "Menunggu backend";
  } finally {
    button.disabled = false;
  }
}

$("refresh").addEventListener("click", loadMarket);
loadMarket();
