FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt 
COPY loTCihazYonetimAPI.py .
COPY database.json .
COPY frontend/ ./frontend/
EXPOSE 5000
CMD ["python", "loTCihazYonetimAPI.py"]

