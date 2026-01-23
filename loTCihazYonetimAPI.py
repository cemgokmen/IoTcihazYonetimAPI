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
    new_device = request.get_json() or {}
    name = (new_device.get("name") or "").strip().upper()

    if not name:
        return jsonify({"error": "Cihaz ismi gerekli!"}), 400

    try:
        devices = load_data()

        # Aynı isim kontrolü (case-insensitive + boşluk kırpma)
        normalized_name = name.lower()
        for d in devices:
            existing_name = (d.get("name") or "").strip().lower()
            if existing_name == normalized_name:
                return jsonify({
                    "error": "Bu isim zaten kullaniliyor!",
                    "field": "name",
                    "value": name
                }), 409
            

        current_time = datetime.datetime.now().isoformat()
        id=str(uuid.uuid4())

        template_format = {
            "id": id,
            "name": name.upper(),
            "location": "Stock",
            "status": "active",
            "created_at": current_time,
            "attributes": [],
            "telemetry": []
        }
        
       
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
        name = (name or "").strip().upper()
        devices = load_data()
        

        for device in devices:
            if device["name"] == name:
                devices.remove(device)
                with open(database_file, 'w') as f:
                    json.dump(devices, f, indent=4)
                return jsonify({"message": "Cihaz basariyla silindi"}), 200
        return jsonify({"error": "Cihaz bulunamadi"}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    

# --- 4. ENDPOINT: CİHAZ GÜNCELLE (PUT) ---
@app.route('/api/devices/<string:name>', methods=['PUT'])
def update_device(name):
    try:
        name = (name or "").strip().upper()

        data = request.get_json()
        if not data:
            return jsonify({"error": "JSON body gerekli!"}), 400

        devices = load_data()

        # 1) Cihazı bul
        device_to_update = None
        for device in devices:
            if device["name"] == name:
                device_to_update = device
                break

        if not device_to_update:
            return jsonify({"error": "Cihaz bulunamadi"}), 404

        # 2) Yeni name geldiyse ve başka cihaz kullanıyorsa engelle
        new_name = data.get("name")
        if new_name:
            new_name = new_name.upper()
            for d in devices:
                if d["name"] == new_name and d is not device_to_update:
                    return jsonify({"error": "Bu isim zaten kullaniliyor!"}), 409
            device_to_update["name"] = new_name

        # 3) Diğer alanları güncelle (geldiyse)
        if "location" in data:
            device_to_update["location"] = data["location"]

        if "status" in data:
            device_to_update["status"] = data["status"]

        if "attributes" in data:
            device_to_update["attributes"] = data["attributes"]

        if "telemetry" in data:
            device_to_update["telemetry"] = data["telemetry"]

        # 4) Dosyaya yaz
        with open(database_file, 'w') as f:
            json.dump(devices, f, indent=4)

        return jsonify(device_to_update), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500



# --- 5. ENDPOINT: TEK CİHAZ GETİR (GET) ---
@app.route('/api/devices/<string:name>', methods=['GET'])
def get_device(name):
    try:
        name = (name or "").strip().upper()
        devices = load_data()
        for device in devices:
            if device["name"] == name:
                return jsonify(device), 200
        return jsonify({"error": "Cihaz bulunamadi"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# Sunucuyu başlat
if __name__=='__main__':
    app.run(debug=True,port=5000)