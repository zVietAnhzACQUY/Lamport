"""
HTTP API Wrapper
"""

from __future__ import annotations

import requests

from config import SERVER

TIMEOUT = 10


def register(
    username: str,
    current_hash: str,
    n: int
):

    return requests.post(
        f"{SERVER}/register",
        json={
            "username": username,
            "current_hash": current_hash,
            "N": n
        },
        timeout=TIMEOUT
    )


def challenge(
    username: str
):

    return requests.post(
        f"{SERVER}/challenge",
        json={
            "username": username
        },
        timeout=TIMEOUT
    )


def login(
    username: str,
    otp: str
):

    return requests.post(
        f"{SERVER}/login",
        json={
            "username": username,
            "otp": otp
        },
        timeout=TIMEOUT
    )


def renew_chain(
    username: str,
    otp: str,
    new_hash: str,
    n: int
):

    return requests.post(
        f"{SERVER}/renew_chain",
        json={
            "username": username,
            "otp": otp,
            "new_hash": new_hash,
            "N": n
        },
        timeout=TIMEOUT
    )