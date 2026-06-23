"""
Lưu dữ liệu bằng users.json
"""

from __future__ import annotations

import json
import os
import threading

DB_PATH = os.path.join(
    os.path.dirname(
        os.path.abspath(__file__)
    ),
    "users.json"
)

LOCK = threading.Lock()


def load_users() -> dict:
    """
    Đọc users.json
    """

    try:

        with open(
            DB_PATH,
            "r",
            encoding="utf-8"
        ) as f:

            return json.load(f)

    except (
        FileNotFoundError,
        json.JSONDecodeError
    ):

        return {}


def save_users(
    users: dict
) -> None:
    """
    Ghi users.json an toàn
    """

    temp = DB_PATH + ".tmp"

    with open(
        temp,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            users,
            f,
            indent=2,
            ensure_ascii=False
        )

    os.replace(
        temp,
        DB_PATH
    )