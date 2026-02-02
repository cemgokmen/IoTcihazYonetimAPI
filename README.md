# IoT Device Management API

This project is an **IoT Device Management API** developed using **Flask**.  
The main goal of this project is to learn:

- REST API logic  
- Frontend and backend communication  
- Basic data structure used in IoT systems  

The project includes a **backend API** and a **simple frontend interface** that uses this API.

---

## 🚀 Project Aim

With this project, I aimed to:

- Learn what a REST API is and how it works  
- Use HTTP methods (**GET, POST, PUT, DELETE**) in practice  
- Understand how frontend communicates with backend endpoints  
- Learn IoT concepts such as **device**, **attribute**, and **telemetry**  
- Build a small but meaningful backend project close to real-life use cases  

---

## 🧱 Project Structure

IoTCihazYonetimAPI/
│
├── IoTCihazYonetimAPI.py # Backend API written with Flask
├── database.json # JSON file that stores device data
├── postman_collection.json # Postman collection for API testing
│
├── frontend/
│ ├── index.html # Simple web interface
│ ├── app.js # Frontend JavaScript (API requests)
│ └── style.css # CSS styles
│
└── README.md

---

## 🛠️ Technologies Used

- **Python**
- **Flask**
- **JSON**
- **HTML / CSS / JavaScript**
- **Postman**

---
<img width="736" height="498" alt="Ekran Resmi 2026-02-02 17 51 47" src="https://github.com/user-attachments/assets/d39ccea1-3f46-4e66-9fce-686ee3a490b2" />

## ⚙️ Installation and Run

### 1️⃣ Install required packages

```bash
pip install flask
2️⃣ Run the backend
python IoTCihazYonetimAPI.py
The backend runs on this address by default:
http://127.0.0.1:5000
📡 API Endpoints (Summary)
🔹 Get All Devices
GET /api/devices
🔹 Create New Device
POST /api/devices
Body (JSON):
{
  "name": "Sensor 1",
  "location": "Stock"
}
🔹 Get Single Device
GET /api/devices/<device_id>
🔹 Update Device
PUT /api/devices/<device_id>
🔹 Delete Device
DELETE /api/devices/<device_id>
🧪 API Testing
A ready-to-use Postman Collection is included in the project:
postman_collection.json
You can import this file into Postman and test all endpoints easily.
🌐 Frontend
The simple frontend inside the frontend/ folder:
Fetches devices from the API
Sends HTTP requests to the backend
Helps visualize frontend–backend communication
This interface is added only for learning purposes.
📌 Notes
This project is for learning and educational purposes
Data is stored in a simple JSON file
In real projects, a database like PostgreSQL or MongoDB should be used
👤 Developer
Cem Gökmen
This project was developed as part of my learning journey to understand
backend development and REST API logic.
## 🖥️ Application Screenshot

<img width="736" height="498" alt="Ekran Resmi 2026-02-02 17 51 47" src="https://github.com/user-attachments/assets/c9e30d24-432b-4adc-be5e-116f0a0193df" />


<img width="736" height="498" alt="Ekran Resmi 2026-02-02 17 51 47" src="https://github.com/user-attachments/assets/2a8096c4-59ff-4d2f-91f7-7a42a05b71a3" />

