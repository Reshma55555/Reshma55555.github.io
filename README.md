# Network Traffic Analyzer (NTA)

A real-time network monitoring and intrusion detection/prevention tool built in Python. It captures live packets, classifies them by protocol, flags known malicious IPs, detects traffic spikes, runs three machine learning models for anomaly detection, and lets you block a threat IP from a browser dashboard.

> M.Tech project, BMS College of Engineering, Bangalore.

---

## Features

- **Live packet capture** with Scapy, with automatic fallback to simulated traffic (demo mode) when raw capture isn't available
- **Protocol classification** across OSI layers 2 to 7: ARP, ICMP, DNS, HTTP, HTTPS, SSH, FTP, TCP, UDP
- **Real-time dashboard** updated every second over WebSocket (Flask-SocketIO)
- **Geo-IP map** of source IPs on an interactive Leaflet map
- **Threat intelligence lookup** against a built-in list of known malicious IPs (Tor exit nodes, C2 servers, botnets, scanners, brute-force sources)
- **Spike detection** using a 5-second sliding window per protocol
- **Deep packet inspection view**: ports, TCP flags, and packet-size stats per protocol
- **ML anomaly detection**: Isolation Forest, LSTM-style temporal predictor, K-Means clustering
- **Email alerts** via Gmail SMTP for threats and spikes
- **One-click IP blocking** through the OS firewall (Windows `netsh`), with unblock support
- **CSV export** of captured packets
- **Dark / light theme** toggle

---

## Architecture

```
Network interface
       |
   capture.py  ------------>  emailer.py        (Gmail alerts)
 (Scapy, classify,
  threat check,               ml_detector.py    (Isolation Forest, LSTM-style, K-Means)
  spike detect,
  geo-IP, firewall)
       |
    app.py  (Flask + Socket.IO, REST API)
       |
 templates/dashboard.html  (Chart.js, Leaflet.js)
```

| File | Role |
|---|---|
| `capture.py` | Packet capture, classification, threat intel, spike detection, geo-IP, block/unblock |
| `ml_detector.py` | Feature extraction and the three ML models |
| `emailer.py` | Gmail SMTP alert sender |
| `app.py` | Flask server, WebSocket push loop, REST API |
| `templates/dashboard.html` | Single-page dashboard UI |

---

## Dashboard tabs

| Tab | What it shows |
|---|---|
| Overview | Totals, protocol pie and bar charts, packet-rate graph, live packet feed, top source IPs |
| Geo Map | Source IPs plotted on a world map (red = known threat) |
| Threats | Flagged IPs with severity, Block IP / Unblock controls |
| Deep Dive | Per-protocol ports, TCP flags, average/min/max packet size |
| Alerts | Spike alert log and email configuration status |
| ML Detector | Isolation Forest, LSTM, and K-Means results with graphs |

---

## Machine learning

Every few seconds a 25-dimensional feature vector is extracted from live traffic: protocol packet ratios (10), protocol byte ratios (10), packet rate, unique source IPs, average packet size, TCP SYN ratio, and top-IP dominance.

| Model | Approach | Flags an anomaly when |
|---|---|---|
| Isolation Forest | Unsupervised, 100 trees | Anomaly score falls below the threshold |
| LSTM-style predictor | Predicts the next traffic window from recent samples | Prediction error exceeds the threshold |
| K-Means (K=4) | Clusters traffic into behaviour groups | Traffic moves into the Scan/Probe cluster |

The models train automatically once a baseline number of samples has been collected. No labelled data is required. The sampling interval and training size are set at the top of `ml_detector.py` (`SAMPLE_EVERY`, `TRAIN_SIZE`); lower them for a faster demo.

---

## Getting started

### Prerequisites

- Python 3.9 or newer
- Windows is the primary target. For live capture on Windows, install [Npcap](https://npcap.com) and run the terminal as Administrator.
- Linux also works (run with `sudo`).

### Install

```bash
git clone <your-repo-url>
cd <your-repo-folder>
pip install -r requirements.txt
```

`requirements.txt`:

```
flask
flask-socketio
scapy
numpy
scikit-learn
```

### Project layout

`dashboard.html` must sit inside a folder named `templates`, otherwise Flask returns a `TemplateNotFound` error:

```
.
├── app.py
├── capture.py
├── ml_detector.py
├── emailer.py
├── requirements.txt
└── templates/
    └── dashboard.html
```

### Run

```bash
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

- With Administrator/root rights and Npcap/libpcap installed, the app captures live traffic.
- Otherwise it switches to **demo mode** (simulated traffic) so every feature can still be explored.

---

## Email alerts (optional)

1. Turn on 2-Step Verification for your Google account, then create an **App Password** at https://myaccount.google.com/apppasswords.
2. Edit `EMAIL_CONFIG` in `emailer.py`:

```python
EMAIL_CONFIG = {
    "sender":    "you@gmail.com",
    "password":  "your-16-char-app-password",
    "receiver":  "you@gmail.com",
    "smtp_host": "smtp.gmail.com",
    "smtp_port": 587,
    "enabled":   True,
}
```

3. Restart the app and use **Alerts -> Send test email** to verify.

**Do not commit real credentials to GitHub.** Before pushing, replace them with placeholders or read them from environment variables, and revoke the App Password if it was ever pushed.

---

## Blocking an IP

On the **Threats** tab, click **Block IP**. The app creates inbound and outbound firewall rules named `NTA_Block_<ip>` and `NTA_Block_<ip>_out`. This requires Administrator rights.

Verify from a terminal:

```bash
netsh advfirewall firewall show rule name=all | findstr NTA
```

Remove a rule manually:

```bash
netsh advfirewall firewall delete rule name="NTA_Block_<ip>"
netsh advfirewall firewall delete rule name="NTA_Block_<ip>_out"
```

---

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Dashboard |
| GET | `/api/stats` | Current traffic statistics (JSON) |
| GET | `/api/ml` | ML model state and results |
| GET | `/api/export` | Download captured packets as CSV |
| GET | `/api/email/status` | Email alert configuration status |
| GET | `/api/email/test` | Send a test email |
| POST | `/api/block` | Block an IP (`{"ip": "x.x.x.x"}`) |
| POST | `/api/unblock` | Remove a block rule |

---

## Trying a demo

1. Start the app and open the dashboard.
2. In a second terminal, generate ICMP traffic: `ping 127.0.0.1 -t -l 65500`
3. Watch the ICMP share jump on **Overview** and a spike alert appear on **Alerts**.
4. Stop with `Ctrl + C`, open **Threats**, and block a flagged IP.

---

## Limitations

- The threat intelligence list is a small static sample, not a live feed. Integrating AbuseIPDB or VirusTotal is a natural next step.
- Encrypted traffic is classified by protocol and port only; payloads are not inspected.
- ML runs on fixed sampling windows, so very short bursts can be missed.
- The "LSTM" model is a lightweight temporal predictor suited to CPU-only machines, not a full deep-learning LSTM.
- Single-host deployment: it only sees traffic passing through the machine's own interface.

---

## Ethical use

Run this tool only on networks and machines you own or are authorised to monitor. The attack-simulation commands above are for local testing only.

---

## Tech stack

Python, Scapy, Flask, Flask-SocketIO, scikit-learn, NumPy, Chart.js, Leaflet.js, OpenStreetMap, ip-api.com (geo-IP).

---

## Author

**Reshma H M**, M.Tech, BMS College of Engineering, Bangalore

---

## License

Add a `LICENSE` file to the repository root (MIT is a common choice for student projects).
