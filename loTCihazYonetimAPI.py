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
    
def save_data(devices):
    with open(database_file, 'w') as f:
        json.dump(devices, f, indent=4)

def find_device_by_name(devices, name):
    name = (name or "").strip().upper()
    for d in devices:
        if (d.get("name") or "").strip().upper() == name:
            return d
    return None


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
    
# ETTRIBUTES ENDPOINTLERI

# 1)--- PUT /api/devices/<name>/attributes/<key> (Add/Update tek attribute ---

@app.route('/api/devices/<string:name>/attributes/<string:key>', methods=['PUT'])
def upsert_attribute(name, key):
    try:
        data = request.get_json() or {}
        value = data.get("value")

        if value is None:
            return jsonify({"error": "value gerekli!"}), 400

        devices = load_data()
        device = find_device_by_name(devices, name)
        if not device:
            return jsonify({"error": "Cihaz bulunamadi"}), 404

        key = (key or "").strip()
        if not key:
            return jsonify({"error": "key bos olamaz!"}), 400

        # attributes liste yoksa oluştur
        if "attributes" not in device or not isinstance(device["attributes"], list):
            device["attributes"] = []

        # aynı key var mı?
        existing = None
        for a in device["attributes"]:
            if (a.get("key") or "").strip() == key:
                existing = a
                break

        if existing:
            existing["value"] = value
        else:
            device["attributes"].append({"key": key, "value": value})

        save_data(devices)

        return jsonify({
            "message": "Attribute saved successfully",
            "key": key,
            "value": value
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

#  2)--- GET /api/devices/<name>/attributes (List attributes) ---

@app.route('/api/devices/<string:name>/attributes', methods=['GET'])
def list_attributes(name):
    try:
        devices = load_data()
        device = find_device_by_name(devices, name)
        if not device:
            return jsonify({"error": "Cihaz bulunamadi"}), 404

        attrs = device.get("attributes") or []
        result = {}
        for a in attrs:
            k = (a.get("key") or "").strip()
            if k:
                result[k] = a.get("value")

        return jsonify(result), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


    
# 3) --- GET /api/devices/<name>/attributes/<key> (Get single) ---

@app.route('/api/devices/<string:name>/attributes/<string:key>', methods=['GET'])
def get_attribute(name, key):
    try:
        devices = load_data()
        device = find_device_by_name(devices, name)
        if not device:
            return jsonify({"error": "Cihaz bulunamadi"}), 404

        key = (key or "").strip()
        attrs = device.get("attributes") or []
        for a in attrs:
            if (a.get("key") or "").strip() == key:
                return jsonify({"key": key, "value": a.get("value")}), 200

        return jsonify({"error": "Attribute bulunamadi"}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# 4) --- DELETE /api/devices/<name>/attributes/<key> (Delete) ---

@app.route('/api/devices/<string:name>/attributes/<string:key>', methods=['DELETE'])
def delete_attribute(name, key):
    try:
        devices = load_data()
        device = find_device_by_name(devices, name)
        if not device:
            return jsonify({"error": "Cihaz bulunamadi"}), 404

        key = (key or "").strip()
        attrs = device.get("attributes") or []

        new_attrs = []
        found = False
        for a in attrs:
            if (a.get("key") or "").strip() == key:
                found = True
            else:
                new_attrs.append(a)

        if not found:
            return jsonify({"error": "Attribute bulunamadi"}), 404

        device["attributes"] = new_attrs
        save_data(devices)

        return jsonify({"message": "Attribute deleted successfully", "key": key}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500



# TELEMETRY ENDPOİNTLERİ

# 1) --- POST /api/devices/<name>/telemetry (Add telemetry, timestamp backend) ---

@app.route('/api/devices/<string:name>/telemetry', methods=['POST'])
def add_telemetry(name):
    try:
        data = request.get_json() or {}
        t_type = (data.get("type") or "").strip()
        value = data.get("value")

        if not t_type:
            return jsonify({"error": "type gerekli!"}), 400
        if value is None:
            return jsonify({"error": "value gerekli!"}), 400

        devices = load_data()
        device = find_device_by_name(devices, name)
        if not device:
            return jsonify({"error": "Cihaz bulunamadi"}), 404

        if "telemetry" not in device or not isinstance(device["telemetry"], list):
            device["telemetry"] = []

        ts = datetime.datetime.now().isoformat()
        device["telemetry"].append({
            "type": t_type,
            "value": value,
            "timestamp": ts
        })

        save_data(devices)

        return jsonify({
            "message": "Telemetry added successfully",
            "timestamp": ts
        }), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# 2) --- GET /api/devices/<name>/telemetry?type=...&limit=... (List history + filtre) ---

@app.route('/api/devices/<string:name>/telemetry', methods=['GET'])
def list_telemetry(name):
    try:
        t_type = (request.args.get("type") or "").strip()
        limit_raw = (request.args.get("limit") or "").strip()

        limit = None
        if limit_raw:
            try:
                limit = int(limit_raw)
                if limit <= 0:
                    limit = None
            except:
                return jsonify({"error": "limit sayi olmali!"}), 400

        devices = load_data()
        device = find_device_by_name(devices, name)
        if not device:
            return jsonify({"error": "Cihaz bulunamadi"}), 404

        items = device.get("telemetry") or []

        # type filtresi
        if t_type:
            items = [x for x in items if (x.get("type") or "").strip() == t_type]

        # newest -> oldest (timestamp string isoformat olduğu için genelde doğru sıralanır)
        items = sorted(items, key=lambda x: x.get("timestamp") or "", reverse=True)

        if limit is not None:
            items = items[:limit]

        return jsonify(items), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# 3) --- GET /api/devices/<name>/telemetry/latest (En son telemetry) ---

@app.route('/api/devices/<string:name>/telemetry/latest', methods=['GET'])
def latest_telemetry(name):
    try:
        devices = load_data()
        device = find_device_by_name(devices, name)
        if not device:
            return jsonify({"error": "Cihaz bulunamadi"}), 404

        items = device.get("telemetry") or []
        if not items:
            return jsonify({"error": "Telemetry yok"}), 404

        latest = max(items, key=lambda x: x.get("timestamp") or "")
        return jsonify(latest), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# 4) --- GET /api/devices/<name>/telemetry/latest/<type> (Type’a göre en son) ---

@app.route('/api/devices/<string:name>/telemetry/latest/<string:t_type>', methods=['GET'])
def latest_telemetry_by_type(name, t_type):
    try:
        t_type = (t_type or "").strip()

        devices = load_data()
        device = find_device_by_name(devices, name)
        if not device:
            return jsonify({"error": "Cihaz bulunamadi"}), 404

        items = device.get("telemetry") or []
        items = [x for x in items if (x.get("type") or "").strip() == t_type]

        if not items:
            return jsonify({"error": "Bu type icin telemetry yok"}), 404

        latest = max(items, key=lambda x: x.get("timestamp") or "")
        return jsonify(latest), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500




# Sunucuyu başlat
if __name__=='__main__':
    app.run(debug=True,port=5000)