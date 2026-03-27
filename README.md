# 🛡️ SOC Engine - Real-Time Geo Monitor

Dashboard de monitoramento de segurança em tempo real utilizando **Python**, **Scapy**, **Socket.io** e **Docker**.

## 🚀 Funcionalidades
- 📡 Captura de pacotes em tempo real com Scapy.
- 🌍 Geolocalização de IPs agressores via MaxMind GeoIP2.
- 🚨 Alertas automáticos de inundação (Flood Detection).
- 📊 Interface responsiva com Leaflet.js e Chart.js.

## 🛠️ Instalação
1. Clone o repositório:
   `git clone https://github.com/SEU_USUARIO/sniffer-soc-dashboard.git`
2. Adicione o banco de dados `GeoLite2-City.mmdb` na pasta `/geoip`.
3. Suba o ambiente com Docker:
   `docker-compose build && docker-compose up`

## ⚠️ Aviso Legal
Este projeto é para fins educacionais e de laboratório. Utilize apenas em redes autorizadas.
