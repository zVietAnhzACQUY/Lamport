"""
Các hàm mật mã cho Lamport OTP
"""

from __future__ import annotations

import hashlib
import hmac
import re

HEX_RE = re.compile(
    r"^[0-9a-f]{64}$"
)


def sha256(value: str) -> str:
    """
    SHA256 hex digest
    """

    return hashlib.sha256(
        value.encode("utf-8")
    ).hexdigest()


def valid_hash(
    value: str
) -> bool:
    """
    Kiểm tra hash SHA256 hex
    """

    if not value:
        return False

    return bool(
        HEX_RE.fullmatch(
            value.strip().lower()
        )
    )


def secure_compare(
    a: str,
    b: str
) -> bool:
    """
    So sánh chống timing attack
    """

    return hmac.compare_digest(
        a.lower(),
        b.lower()
    )