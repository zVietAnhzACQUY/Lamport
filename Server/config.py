"""
Cấu hình Server Lamport OTP
"""

import os

# 0.0.0.0 để client VM khác truy cập được
BIND_HOST = os.environ.get(
    "LAMPORT_BIND_HOST",
    "0.0.0.0"
)

PORT = int(
    os.environ.get(
        "LAMPORT_SERVER_PORT",
        "5000"
    )
)

# Độ dài hash chain cho phép
MIN_N = 10
MAX_N = 10000

# Chỉ cho Re-Key khi còn ít OTP
REKEY_THRESHOLD = 5