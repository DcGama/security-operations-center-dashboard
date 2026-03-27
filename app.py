from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO
from flask_cors import CORS
from scapy.all import sniff, IP
import threading
import time
import geoip2.database
from collections import defaultdict, deque
import os

app = Flask(__name__)
CORS(app)
# Configuração para tempo real
socketio = SocketIO(app, cors_allowed_origins="*")

# --- CONFIGURAÇÕES ---
MAX_LOGS = 50
logs = deque(maxlen=MAX_LOGS)
alerts = deque(maxlen=15)
packet_counts = defaultdict(int)

# Caminho atualizado para a pasta geoip
GEOIP_DB_PATH = os.path.join("geoip", "GeoLite2-City.mmdb")

def get_geo_info(ip):
    """Consulta o banco de dados MaxMind na pasta geoip/"""
    try:
        # Ignorar IPs de rede local (RFC1918) pois não existem no GeoIP público
        if ip.startswith(("192.168.", "10.", "172.16.", "127.", "172.")):
            return {"country": "Rede Local", "city": "Interno", "lat": 0, "lon": 0}

        if os.path.exists(GEOIP_DB_PATH):
            with geoip2.database.Reader(GEOIP_DB_PATH) as reader:
                response = reader.city(ip)
                return {
                    "country": response.country.name or "Desconhecido",
                    "city": response.city.name or "N/A",
                    "lat": response.location.latitude or 0,
                    "lon": response.location.longitude or 0
                }
    except Exception:
        pass
    return {"country": "Desconhecido", "city": "N/A", "lat": 0, "lon": 0}

def process_packet(packet):
    if packet.haslayer(IP):
        src = packet[IP].src
        dst = packet[IP].dst
        timestamp = time.strftime("%H:%M:%S")

        # Busca localização do IP
        geo = get_geo_info(src)

        log_entry = {
            "time": timestamp,
            "src": src,
            "dst": dst,
            "country": geo["country"],
            "city": geo["city"],
            "lat": geo["lat"],
            "lon": geo["lon"]
        }
        
        logs.append(log_entry)
        packet_counts[src] += 1

        # Envia o pacote para o Frontend INSTANTANEAMENTE
        socketio.emit('new_packet', log_entry)

        # Alerta de Flood (Mais de 50 pacotes do mesmo IP)
        if packet_counts[src] > 50:
            msg = f"ALERTA DE FLOOD: {src} ({geo['country']})"
            alert_data = {"time": timestamp, "msg": msg}
            if not alerts or alerts[0]["msg"] != msg:
                alerts.appendleft(alert_data)
                socketio.emit('new_alert', alert_data)

def start_sniffer():
    print(f"🚀 Sniffer iniciado. Buscando base em: {GEOIP_DB_PATH}")
    sniff(prn=process_packet, store=0)

@app.route("/")
def index():
    return render_template("index.html")

if __name__ == "__main__":
    # Inicia captura em background
    t = threading.Thread(target=start_sniffer, daemon=True)
    t.start()
    
    # Roda o servidor SocketIO
    socketio.run(app, host="0.0.0.0", port=5000, debug=False, allow_unsafe_werkzeug=True)
