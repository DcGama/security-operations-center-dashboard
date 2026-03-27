FROM python:3.11-slim

# Instala tcpdump e libpcap para o Scapy funcionar
RUN apt-get update && apt-get install -y tcpdump libpcap-dev && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Instala dependências Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia todo o projeto (incluindo a pasta geoip)
COPY . .

# Permissão de leitura para o banco de dados
RUN chmod -R 755 /app/geoip

EXPOSE 5000

CMD ["python", "app.py"]
