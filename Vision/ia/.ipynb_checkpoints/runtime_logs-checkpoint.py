from collections import deque
from datetime import datetime

# 50 derniers logs max (ajuste si besoin)
LOG_BUFFER = deque(maxlen=50)

def add_log(message):
    LOG_BUFFER.append({
        "timestamp": datetime.now().strftime("%H:%M:%S"),
        "message": message
    })

def get_logs():
    return list(LOG_BUFFER)
