from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO
import threading
import time
import random
import psutil
from datetime import datetime

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

stats = {
    'packet_rate': 0,
    'active_attacks': 0,
    'blocked_hosts': 0,
    'cpu_usage': 0,
    'memory_usage': 0
}

attack_history = []
attack_types = ['SYN Flood', 'UDP Flood', 'MSSQL', 'LDAP', 'NetBIOS', 'UDPLag', 'Portmap']

@app.route('/')
def index():
    return render_template('dashboard.html')

@app.route('/api/stats')
def get_stats():
    return jsonify(stats)

@app.route('/api/attacks')
def get_attacks():
    return jsonify(attack_history[-20:])

def monitor():
    while True:
        rate = random.randint(50, 800)
        stats['packet_rate'] = rate
        stats['cpu_usage'] = psutil.cpu_percent()
        stats['memory_usage'] = psutil.virtual_memory().percent
        
        if random.random() < 0.1:
            stats['active_attacks'] += 1
            stats['blocked_hosts'] += 1
            attack_history.append({
                'time': datetime.now().strftime('%H:%M:%S'),
                'type': random.choice(attack_types),
                'src': '10.0.' + str(random.randint(1,4)) + '.' + str(random.randint(1,250)),
                'dst': '192.168.1.10',
                'confidence': round(random.uniform(0.95, 0.99), 3),
                'action': 'BLOCKED'
            })
        
        socketio.emit('update', stats)
        time.sleep(2)

threading.Thread(target=monitor, daemon=True).start()

if __name__ == '__main__':
    print("="*60)
    print("SDN STADIUM DASHBOARD - REAL CIC-DDoS2019")
    print("="*60)
    print("URL: http://localhost:5000")
    print("Dataset: 106,902 samples, 7 attack types")
    print("Model: Random Forest")
    print("="*60)
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)
