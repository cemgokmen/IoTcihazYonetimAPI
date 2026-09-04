from flask import Flask, request, jsonify
from flask_cors import CORS
from flasgger import Swagger, swag_from
import json
import os
import datetime
import uuid
import psycopg2
import psycopg2.extras
import time

app = Flask(__name__)  # Uygulamamızı başlatıyoruz
CORS(app)
swagger = Swagger(app)
database_file = 'database.json'  # Veritabanı dosyamızın adı (Sabit değişken)
DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_NAME = os.environ.get("DB_NAME", "iotdb")
DB_USER = os.environ.get("DB_USER", "iotuser")
DB_PASS = os.environ.get("DB_PASS", "iotsifre123")
common_responses = {
    "400": {
        "description": "Bad Request",
        "schema": {
            "type": "object",
            "properties": {"error": {"type": "string"}}
        },
        "examples": {"application/json": {"error": "JSON body gerekli!"}}
    },
    "404": {
        "description": "Not Found",
        "schema": {
            "type": "object",
            "properties": {"error": {"type": "string"}}
        },
        "examples": {"application/json": {"error": "Cihaz bulunamadi"}}
    },
    "409": {
        "description": "Conflict",
        "schema": {
            "type": "object",
            "properties": {"error": {"type": "string"}}
        },
        "examples": {"application/json": {"error": "Bu isim zaten kullaniliyor!"}}
    },
    "500": {
        "description": "Internal Server Error",
        "schema": {
            "type": "object",
            "properties": {"error": {"type": "string"}}
        }
    }
}

# --- YARDIMCI FONKSİYONLAR ---
def baglan():
    """PostgreSQL'e baglanir. Hazir degilse birkac kez dener."""
    for deneme in range(15):
        try:
            return psycopg2.connect(
                host=DB_HOST,
                dbname=DB_NAME,
                user=DB_USER,
                password=DB_PASS,
            )
        except psycopg2.OperationalError:
            print(f"Veritabani hazir degil ({deneme + 1}/15)", flush=True)
            time.sleep(2)
    raise Exception("Veritabanina baglanilamadi")


def load_data():
    """Veritabanindan tum cihazlari JSON yapisinda okur."""
    conn = baglan()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    cur.execute("SELECT * FROM devices ORDER BY created_at")
    cihazlar = [dict(satir) for satir in cur.fetchall()]

    for cihaz in cihazlar:
        cur.execute(
            "SELECT key, value FROM attributes WHERE device_id = %s",
            (cihaz["id"],)
        )
        cihaz["attributes"] = [dict(s) for s in cur.fetchall()]

        cur.execute(
            "SELECT type, value, timestamp FROM telemetry WHERE device_id = %s",
            (cihaz["id"],)
        )
        cihaz["telemetry"] = [dict(s) for s in cur.fetchall()]

    cur.close()
    conn.close()
    return cihazlar


def save_data(devices):
    """Tum listeyi veritabanina yazar."""
    conn = baglan()
    cur = conn.cursor()

    cur.execute("DELETE FROM telemetry")
    cur.execute("DELETE FROM attributes")
    cur.execute("DELETE FROM devices")

    for cihaz in devices:
        cur.execute(
            "INSERT INTO devices (id, name, location, status, created_at) "
            "VALUES (%s, %s, %s, %s, %s)",
            (
                cihaz.get("id"),
                cihaz.get("name"),
                cihaz.get("location"),
                cihaz.get("status"),
                cihaz.get("created_at"),
            )
        )

        for attr in cihaz.get("attributes", []):
            cur.execute(
                "INSERT INTO attributes (device_id, key, value) VALUES (%s, %s, %s)",
                (cihaz.get("id"), attr.get("key"), str(attr.get("value")))
            )

        for tel in cihaz.get("telemetry", []):
            cur.execute(
                "INSERT INTO telemetry (device_id, type, value, timestamp) "
                "VALUES (%s, %s, %s, %s)",
                (
                    cihaz.get("id"),
                    tel.get("type"),
                    str(tel.get("value")),
                    tel.get("timestamp"),
                )
            )

    conn.commit()
    cur.close()
    conn.close()

def find_device_by_name(devices, name):
    name = (name or "").strip().upper()
    for d in devices:
        if (d.get("name") or "").strip().upper() == name:
            return d
    return None


# --- 1) ENDPOINT: YENİ CİHAZ EKLE (POST) ---
@swag_from({
    "tags": ["Devices"],
    "summary": "Create new device",
    "consumes": ["application/json"],
    "parameters": [
        {
            "name": "body",
            "in": "body",
            "required": True,
            "schema": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "location": {"type": "string"},
                    "status": {"type": "string"}
                },
                "required": ["name"]
            }
        }
    ],
    "responses": {
        "200": {"description": "Device created successfully"},
        **common_responses
    }
})


@app.route('/api/devices', methods=['POST'])
def create_device():
    new_device = request.get_json(silent=True) or request.form.to_dict() or {}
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
    
        save_data(devices)
        
        return jsonify(template_format), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- 2. ENDPOINT: CİHAZ SİL (DELETE) ---
@swag_from ({
    "tags": ["Devices"],
    "summary": "Delete device by name",
    "parameters": [
        {
            "name": "name",
            "in": "path",
            "type": "string",
            "required": True,
            "description": "Cihaz ismi"
        }
    ],
    "responses":{
        "200":{"description": "Device deleted successfully"},
        **common_responses
    }
})

@app.route('/api/devices/<string:name>', methods=['DELETE'])
def delete_device(name):
    try:
        name = (name or "").strip().upper()
        devices = load_data()
        if name == "":
            return jsonify({"error": "Cihaz ismi gerekli!"}), 400

        for device in devices:
            if device["name"] == name:
                devices.remove(device)
                save_data(devices)
                return jsonify({"message": "Cihaz basariyla silindi"}), 200
        return jsonify({"error": "Cihaz bulunamadi"}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    

# --- 3. ENDPOINT: CİHAZ GÜNCELLE (PUT) ---
@swag_from ({
    "tags": ["Devices"],
    "summary": "update device by name",
    "parameters":[
        {
            "name": "name",
            "in": "formData",
            "type": "string",
            "required": True,   
            "description": "Cihaz ismi"
        }
    
    ],
    "responses":{
        "200":{"description": "Device updated successfully"},
        **common_responses
    }

})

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
        save_data(devices)

        return jsonify(device_to_update), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500



# --- 4. ENDPOINT:  CİHAZ GETİR (GET) ---
@swag_from ({
    "tags": ["Devices"],
    "summary": "Get device by name (if name is empty returns all devices)",
    "parameters": [
        {
            "name": "name",
            "in": "path",
            "type": "string",
            "description": "Cihaz ismi (boşsa tüm cihazları döner)"
        }
    ],
    "responses": {
        "200": {"description": "Device details or list of devices"},
        **common_responses
    }
})

@app.route('/api/devices/', methods=['GET'])
@app.route('/api/devices/<string:name>', methods=['GET'])
def get_device(name=None):
    try:
        name = (name or "").strip().upper()
        devices = load_data()

        if not name:
            return jsonify(devices), 200  # name yoksa tüm cihazlar

        for device in devices:
            if device["name"] == name:
                return jsonify(device), 200

        return jsonify({"error": "Cihaz bulunamadi"}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    
# ETTRIBUTES ENDPOINTLERI

# 1)--- PUT /api/devices/<name>/attributes/<key> (Add/Update tek attribute ---
@swag_from({
    "tags": ["Attributes"],
    "summary": "Add or update single attribute",
    "consumes": ["application/json"],
    "parameters": [
        {
            "name": "name",
            "in": "path",
            "type": "string",
            "required": True,
            "description": "Cihaz ismi"
        },
        {
            "name": "key",
            "in": "path",
            "type": "string",
            "required": True,
            "description": "Attribute key"
        },
        {
            "name": "body",
            "in": "body",
            "required": True,
            "schema": {
                "type": "object",
                "properties": {
                    "value": {"type": "string", "description": "Attribute value"}
                },
                "required": ["value"]
            }
        }
    ],
    "responses": {
        "200": {"description": "Attribute saved successfully"},
        **common_responses
    }
})


@app.route('/api/devices/<string:name>/attributes/<string:key>', methods=['PUT'])
def upsert_attribute(name, key):
    try:
        data = request.get_json(silent=True) or request.form.to_dict() or {}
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
@swag_from({
    "tags": ["Attributes"],
    "summary": "List all attributes of a device",
    "parameters":  [
        {
            "name": "name",
            "in": "path",
            "type": "string",
            "description": "Cihaz ismi"
        }
    ],
    "responses": {
        "200": {"description": "Attributes list (newest first)"},
        **common_responses
    }
})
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
@swag_from({
    "tags": ["Attributes"],
    "summary": "Get single attribute by key",
    "parameters": [
        {
            "name": "name",
            "in": "path",
            "type": "string",
            "required": True,
            "description": "Cihaz ismi"
        },
        {
            "name": "key",
            "in": "path",
            "type": "string",
            "required": True,
            "description": "Attribute key"
        }
    ],
    "responses": {
        "200": {"description": "Attribute details"},
        **common_responses
    }
})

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
@swag_from({
    "tags": ["Attributes"],
    "summary": "Delete single attribute by key",
    "parameters": [
        {
            "name": "name",
            "in": "path",
            "type": "string",
            "required": True,
            "description": "Cihaz ismi"
        },
        {
            "name": "key",
            "in": "path",
            "type": "string",
            "required": True,
            "description": "Attribute key"
        }
    ],
    "responses": {
        "200": {"description": "Attribute deleted successfully"},
        **common_responses
    }
})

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
@swag_from({
    "tags": ["Telemetry"],
    "summary": "Add telemetry data to a device",
    "consumes": ["application/json"],
    "parameters": [
        {
            "name": "name",
            "in": "path",
            "type": "string",
            "required": True,
            "description": "Cihaz ismi"
        },
        {
            "name": "body",
            "in": "body",
            "required": True,
            "schema": {
                "type": "object",
                "properties": {
                    "type": {"type": "string", "description": "Telemetry type (örn: temperature)"},
                    "value": {"type": "string", "description": "Telemetry value (örn: 23.6)"}
                },
                "required": ["type", "value"]
            }
        }
    ],
    "responses": {
        "201": {"description": "Telemetry added successfully"},
        **common_responses
    }
})

@app.route('/api/devices/<string:name>/telemetry', methods=['POST'])
def add_telemetry(name):
    try:
        data = request.get_json(silent=True) or request.form.to_dict() or {}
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
@swag_from({
    "tags": ["Telemetry"],
    "summary": "List telemetry data with optional filtering",
    "parameters": [
        {
            "name": "name",
            "in": "path",
            "type": "string",
            "description": "Cihaz ismi"
        },
        {
            "name": "type",
            "in": "query",
            "type": "string",
            "description": "Filter by telemetry type"
        },
        {
            "name": "limit",
            "in": "query",
            "type": "integer",
            "description": "Limit number of results"
        }
    ],
    "responses": {
        "200": {"description": "Telemetry list (newest first)"},
        **common_responses
    }
})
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
@swag_from({
    "tags": ["Telemetry"],
    "summary": "Get latest telemetry data",
    "parameters": [
        {
            "name": "name",
            "in": "path",
            "type": "string",
            "description": "Cihaz ismi"
        }
    ],
    "responses": {
        "200": {"description": "Latest telemetry data"},
        **common_responses
    }
})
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
@swag_from({
    "tags": ["Telemetry"],
    "summary": "Get latest telemetry data by type",
    "parameters": [
        {
            "name": "name",
            "in": "path",
            "type": "string",
            "description": "Cihaz ismi"
        },
        {
            "name": "t_type",
            "in": "path",
            "type": "string",
            "description": "Telemetry type"
        }
    ],
    "responses": {
        "200": {"description": "Latest telemetry data for the specified type"},
        **common_responses
    }
})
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
     app.run(host="0.0.0.0", port=5000)
    
# http://127.0.0.1:5000/apidocs/ adresinden Swagger dokümantasyonuna ulaşabilirsiniz.
# frontendi terminalden çalıştırıp http://127.0.0.1:5500/ adresinden frontend arayüzüne ulaşabilirsiniz.
