from flask import Flask, request, jsonify
import json
import os
import datetime
import uuid

app = Flask(__name__)  # Uygulamamızı başlatıyoruz
database_file = 'database.json'  # Veritabanı dosyamızın adı (Sabit değişken)

# --- YARDIMCI FONKSİYONLAR ---
# Bu fonksiyonlar kod tekrarını önler (DRY Prensibi)

def load_data():
    if not os.path.exists(database_file):
        return[]
    with open(database_file,'r') as f:
        return json.load(f)



# ---Endpoint 1 : Listeleme (GET)---
@app.route('/api/devices', methods=['GET'])
def get_devices():
    
    devices = load_data() #1. dosyadan veriyi çek
    return jsonify(devices), 200 # 2. JSON olarak kullanıcıya sun (200: OK)


# --- 2. ENDPOINT: YENİ CİHAZ EKLE (POST) ---
@app.route('/api/devices', methods=['POST'])
def create_device():
    new_device = request.get_json()
    name = new_device.get("name")

    if not name:
        return jsonify({"error": "Cihaz ismi gerekli!"}), 400

    try:
        current_time = datetime.datetime.now().isoformat()
        id=str(uuid.uuid4())

        devices = load_data()

        template_format = {
            "id": id,
            "name": name,
            "location": "Stock",
            "status": "active",
            "created_at": current_time,
            "attributes": [],
            "telemetry": []
        }
        
        for d in devices:
            if d["name"] == name:
                return jsonify({"error": "Bu isim zaten kullaniliyor!"}), 400

        devices.append(template_format)
    
        with open(database_file, 'w') as f:
            json.dump(devices, f, indent=4)
        
        return jsonify(template_format), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# --- 3. ENDPOINT: CİHAZ SİL (DELETE) ---
@app.route('/api/devices/<string:name>', methods=['DELETE'])
def delete_device(name):
    try:
        devices = load_data()
        # İsmi, URL'den gelen 'name' ile EŞLEŞMEYENLERİ yeni listeye alıyoruz.
        # (Yani eşleşeni dışarıda bırakarak silmiş oluyoruz)
        updated_devices = [device for device in devices if device["name"] != name]
        # Eğer liste boyutu değişmediyse, o isimde cihaz yok demektir
        if len(devices) == len(updated_devices):
            return jsonify({"error": "Bu isimde cihaz bulunamadi"}), 404
        # Dosyayı senin kodundaki 'create_device' fonksiyonunla aynı yöntemle açıp güncelliyoruz
        with open(database_file, 'w') as f:
            json.dump(updated_devices, f, indent=4)
            
        return jsonify({"message": "Cihaz basariyla silindi"}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500



# Sunucuyu başlat
if __name__=='__main__':
    app.run(debug=True,port=5000)