"""
replay_test.py

Thực nghiệm Replay Attack trên hệ thống Lamport OTP.

Điều kiện:
- Người dùng đã đăng nhập thành công trước đó.
- Wireshark đã thu được OTP vừa sử dụng.
- Script này chỉ gửi lại OTP cũ.
"""

import requests

SERVER = "http://192.168.227.161:5000"

REQUEST_TIMEOUT = 10


def replay_attack(
    username: str,
    stolen_otp: str
) -> None:

    print("=" * 60)
    print("REPLAY ATTACK TEST")
    print("=" * 60)

    response = requests.post(
        f"{SERVER}/login",
        json={
            "username": username,
            "otp": stolen_otp
        },
        timeout=REQUEST_TIMEOUT
    )

    print(f"HTTP Status: {response.status_code}")

    try:
        print(response.json())
    except Exception:
        print(response.text)


if __name__ == "__main__":

    USERNAME = "alice"

    STOLEN_OTP = (
        "d311xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
    )

    replay_attack(
        USERNAME,
        STOLEN_OTP
    )