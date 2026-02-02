// 1) Backend adresi (tüm istekler buraya gidecek)
let BASE_URL = localStorage.getItem("BASE_URL") || "http://127.0.0.1:5000";
alert("app.js yüklendi ✅");
// Küçük yardımcı: ekrandan eleman alma
const $ = (id) => document.getElementById(id);

// Output basma
function show(data) {
  $("out").textContent = typeof data === "string" ? data : JSON.stringify(data, null, 2);
}

// 2) Tek bir yerden API çağıracağız (fetch sarmalı)
async function request(path, options = {}) {
  const url = BASE_URL + path;

  // JSON body varsa Content-Type ekle
  if (options.body) {
    options.headers = { ...(options.headers || {}), "Content-Type": "application/json" };
  }

  // fetch = tarayıcıdan backend'e HTTP isteği atar
  const res = await fetch(url, options);

  // gelen body'yi okuyalım (JSON ise parse edeceğiz)
  const text = await res.text();
  let data = text;
  try { data = text ? JSON.parse(text) : null; } catch {}

  // HTTP hata ise (404, 400, 409...)
  if (!res.ok) {
    throw { status: res.status, data };
  }

  return data;
}

// 3) UI: Base URL Kaydet + Swagger link
function syncLinks() {
  $("baseUrl").value = BASE_URL;
  $("swagger").href = BASE_URL + "/apidocs/";
}
$("saveBase").addEventListener("click", () => {
  BASE_URL = $("baseUrl").value.trim().replace(/\/+$/, "");
  localStorage.setItem("BASE_URL", BASE_URL);
  syncLinks();
  show({ message: "Base URL kaydedildi", BASE_URL });
});

syncLinks();

// 4) Devices: GET all
$("btnList").addEventListener("click", async () => {
  try {
    const data = await request("/api/devices/");
    show(data);
  } catch (e) {
    show(e);
  }
});

// 5) Devices: POST create
$("btnCreate").addEventListener("click", async () => {
  const name = $("newDeviceName").value.trim();
  if (!name) return show("name gerekli!");

  try {
    const data = await request("/api/devices", {
      method: "POST",
      body: JSON.stringify({ name })
    });
    show(data);
  } catch (e) {
    show(e);
  }
});

// 6) Devices: GET one (path param = name)
$("btnGetOne").addEventListener("click", async () => {
  const name = $("deviceName").value.trim();
  if (!name) return show("name gerekli!");

  try {
    const data = await request("/api/devices/" + encodeURIComponent(name));
    show(data);
  } catch (e) {
    show(e);
  }
});

// 7) Devices: DELETE
$("btnDelete").addEventListener("click", async () => {
  const name = $("deviceName").value.trim();
  if (!name) return show("name gerekli!");

  try {
    const data = await request("/api/devices/" + encodeURIComponent(name), {
      method: "DELETE"
    });
    show(data);
  } catch (e) {
    show(e);
  }
});

// 8) Devices: PUT update (body opsiyonel alanlarla)
$("btnUpdate").addEventListener("click", async () => {
  const name = $("deviceName").value.trim();
  if (!name) return show("name gerekli!");

  const body = {};
  const location = $("updLocation").value.trim();
  const status = $("updStatus").value.trim();
  const newName = $("updNewName").value.trim();

  if (location) body.location = location;
  if (status) body.status = status;
  if (newName) body.name = newName;

  if (Object.keys(body).length === 0) return show("PUT için en az 1 alan gir (location/status/name)");

  try {
    const data = await request("/api/devices/" + encodeURIComponent(name), {
      method: "PUT",
      body: JSON.stringify(body)
    });
    show(data);
  } catch (e) {
    show(e);
  }
});

/* =========================
   ATTRIBUTES (seçili cihaz = deviceName input'u)
   Endpoints:
   PUT   /api/devices/<name>/attributes/<key>   body: {value}
   GET   /api/devices/<name>/attributes
   GET   /api/devices/<name>/attributes/<key>
   DELETE/api/devices/<name>/attributes/<key>
========================= */

function getSelectedDeviceName() {
  const name = $("deviceName").value.trim();
  if (!name) throw "Önce deviceName doldur (örn: SENSOR-3)";
  return name;
}

$("btnAttrUpsert").addEventListener("click", async () => {
  try {
    const name = getSelectedDeviceName();
    const key = $("attrKey").value.trim();
    const value = $("attrValue").value.trim();
    if (!key) return show("key gerekli!");
    if (!value) return show("value gerekli!");

    const data = await request(`/api/devices/${encodeURIComponent(name)}/attributes/${encodeURIComponent(key)}`, {
      method: "PUT",
      body: JSON.stringify({ value })
    });
    show(data);
  } catch (e) {
    show(e);
  }
});

$("btnAttrList").addEventListener("click", async () => {
  try {
    const name = getSelectedDeviceName();
    const data = await request(`/api/devices/${encodeURIComponent(name)}/attributes`);
    show(data);
  } catch (e) {
    show(e);
  }
});

$("btnAttrGetOne").addEventListener("click", async () => {
  try {
    const name = getSelectedDeviceName();
    const key = $("attrKey").value.trim();
    if (!key) return show("key gerekli!");

    const data = await request(`/api/devices/${encodeURIComponent(name)}/attributes/${encodeURIComponent(key)}`);
    show(data);
  } catch (e) {
    show(e);
  }
});

$("btnAttrDelete").addEventListener("click", async () => {
  try {
    const name = getSelectedDeviceName();
    const key = $("attrKey").value.trim();
    if (!key) return show("key gerekli!");

    const data = await request(`/api/devices/${encodeURIComponent(name)}/attributes/${encodeURIComponent(key)}`, {
      method: "DELETE"
    });
    show(data);
  } catch (e) {
    show(e);
  }
});

/* =========================
   TELEMETRY
   POST /api/devices/<name>/telemetry body:{type,value}
   GET  /api/devices/<name>/telemetry?type=&limit=
   GET  /api/devices/<name>/telemetry/latest
   GET  /api/devices/<name>/telemetry/latest/<type>
========================= */

$("btnTelAdd").addEventListener("click", async () => {
  try {
    const name = getSelectedDeviceName();
    const type = $("telType").value.trim();
    const valueRaw = $("telValue").value.trim();
    if (!type) return show("type gerekli!");
    if (!valueRaw) return show("value gerekli!");

    // sayı gibi duruyorsa number'a çevir (23.6 gibi)
    let value = valueRaw;
    const n = Number(valueRaw);
    if (!Number.isNaN(n)) value = n;

    const data = await request(`/api/devices/${encodeURIComponent(name)}/telemetry`, {
      method: "POST",
      body: JSON.stringify({ type, value })
    });
    show(data);
  } catch (e) {
    show(e);
  }
});

$("btnTelList").addEventListener("click", async () => {
  try {
    const name = getSelectedDeviceName();
    const type = $("telFilterType").value.trim();
    const limit = $("telLimit").value.trim();

    const params = new URLSearchParams();
    if (type) params.set("type", type);
    if (limit) params.set("limit", limit);

    const qs = params.toString() ? "?" + params.toString() : "";

    const data = await request(`/api/devices/${encodeURIComponent(name)}/telemetry${qs}`);
    show(data);
  } catch (e) {
    show(e);
  }
});

$("btnTelLatest").addEventListener("click", async () => {
  try {
    const name = getSelectedDeviceName();
    const data = await request(`/api/devices/${encodeURIComponent(name)}/telemetry/latest`);
    show(data);
  } catch (e) {
    show(e);
  }
});

$("btnTelLatestByType").addEventListener("click", async () => {
  try {
    const name = getSelectedDeviceName();
    const type = $("telLatestType").value.trim();
    if (!type) return show("type gerekli!");

    const data = await request(`/api/devices/${encodeURIComponent(name)}/telemetry/latest/${encodeURIComponent(type)}`);
    show(data);
  } catch (e) {
    show(e);
  }
});
