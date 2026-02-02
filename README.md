# IoT Cihaz Yönetimi (Flask API + Frontend)

Bu proje, Flask ile geliştirilmiş bir **IoT cihaz yönetim API’si** ve bu API’yi kullanan
**HTML + JavaScript tabanlı basit bir frontend arayüzünden** oluşur.

Projenin amacı:
- REST API mantığını öğrenmek
- Frontend ile backend’in endpointler üzerinden nasıl haberleştiğini görmek
- IoT sistemlerinde kullanılan cihaz, attribute ve telemetry yapısını anlamaktır.

---

## Proje Yapısı

- IoTCihazYonetimAPI.py  
  Flask ile yazılmış backend API. Tüm endpointler burada tanımlıdır.

- database.json  
  Cihazların, attribute’ların ve telemetry verilerinin tutulduğu JSON dosyası.

- postman_collection.json  
  API endpointlerini Postman üzerinden test etmek için hazırlanmış koleksiyon.

- frontend/
  - index.html → Web arayüzü
  - app.js → Frontend JavaScript dosyası (tüm API çağrıları burada yapılır)
  - style.css → Basit stil dosyası

---

## Backend (Flask API)

Backend Flask ile çalışır ve varsayılan olarak şu adreste ayağa kalkar:

http://127.0.0.1:5000

Swagger (API dokümantasyonu):

http://127.0.0.1:5000/apidocs/

Backend’i çalıştırmak için:

```bash
python IoTCihazYonetimAPI.py 
