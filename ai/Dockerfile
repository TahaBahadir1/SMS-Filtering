FROM python:3.11-slim

WORKDIR /app

# Bağımlılıkları önbellekli katmanda kur
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# AI betikleri, veri setleri ve model varlıkları
COPY . .

# Varsayılan olarak 40 mesajlık adversarial dayanıklılık doğrulamasını çalıştır
CMD ["python", "adversarial_evaluation.py"]
