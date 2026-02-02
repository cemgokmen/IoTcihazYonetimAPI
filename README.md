# IoT Cihaz Yönetimi API

Bu proje, **Flask** kullanılarak geliştirilmiş basit bir **IoT cihaz yönetim API’sidir**.  
Amaç; **REST API mantığını**, **frontend–backend iletişimini** ve **IoT veri yapısını**
(pratik şekilde) öğrenmektir.

Proje; bir backend API ve bu API’yi kullanan basit bir frontend arayüzünden oluşur.

---

## 🚀 Projenin Amacı

Bu proje ile şunlar hedeflenmiştir:

- REST API nedir, nasıl çalışır öğrenmek
- HTTP metodlarını (GET, POST, PUT, DELETE) pratikte görmek
- Frontend’in backend endpoint’leri ile nasıl haberleştiğini anlamak
- IoT sistemlerinde kullanılan **device**, **attribute** ve **telemetry** kavramlarını öğrenmek
- Gerçek hayata yakın, küçük ama anlamlı bir backend projesi geliştirmek

---

## 🧱 Proje Yapısı

IoTCihazYonetimAPI/
│
├── IoTCihazYonetimAPI.py # Flask ile yazılmış backend API
├── database.json # Cihaz verilerinin tutulduğu JSON dosyası
├── postman_collection.json # API testleri için Postman koleksiyonu
│
├── frontend/
│ ├── index.html # Basit web arayüzü
│ ├── app.js # Frontend JavaScript (API çağrıları)
│ └── style.css # Stil dosyası
│
└── README.md

---

## 🛠️ Kullanılan Teknolojiler

- **Python**
- **Flask**
- **JSON**
- **HTML / CSS / JavaScript**
- **Postman**

---

## ⚙️ Kurulum ve Çalıştırma

### 1️⃣ Gerekli paketleri yükle

```bash
pip install flask
2️⃣ Backend’i çalıştır
python IoTCihazYonetimAPI.py
Backend varsayılan olarak şu adreste çalışır:
http://127.0.0.1:5000
📡 API Endpointleri (Özet)
🔹 Cihazları Listele
GET /api/devices
🔹 Yeni Cihaz Ekle
POST /api/devices
Body (JSON):
{
  "name": "Sensor 1",
  "location": "Stock"
}
🔹 Tek Cihaz Getir
GET /api/devices/<device_id>
🔹 Cihaz Güncelle
PUT /api/devices/<device_id>
🔹 Cihaz Sil
DELETE /api/devices/<device_id>
🧪 API Testleri
API testleri için projede hazır bir Postman Collection bulunmaktadır:
postman_collection.json
Bu dosyayı Postman’e import ederek tüm endpoint’leri kolayca test edebilirsiniz.
🌐 Frontend
frontend/ klasörü altında bulunan basit web arayüzü:
API’den cihazları çeker
Backend ile HTTP istekleri üzerinden haberleşir
Frontend–backend ilişkisini görselleştirmek amacıyla eklenmiştir
📌 Notlar
Bu proje eğitim ve öğrenme amaçlıdır
Veriler basitlik adına JSON dosyasında tutulmaktadır
Gerçek projelerde veritabanı (PostgreSQL, MongoDB vb.) kullanılması önerilir
👤 Geliştirici
Cem Gökmen
Bu proje, backend ve REST API mantığını öğrenme sürecinin bir parçası olarak geliştirilmiştir.
---

