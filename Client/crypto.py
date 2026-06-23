"""
Lamport Hash Chain
"""

from __future__ import annotations

import hashlib


def sha256(value: str) -> str:

    return hashlib.sha256(
        value.encode("utf-8")
    ).hexdigest()


def chain(
    seed: str,
    steps: int
) -> str:

    if steps < 0:
        raise ValueError(
            "steps must >= 0"
        )

    h = seed

    for _ in range(steps):
        h = sha256(h)

    return h


def chain_top(
    secret: str,
    n: int
) -> str:
    """
    H^n(S)
    """

    return chain(
        secret,
        n
    )


def otp_for_counter(
    secret: str,
    counter: int
) -> str:
    """
    Counter=100 -> H^99(S)
    Counter=99  -> H^98(S)
    """

    if counter <= 0:
        raise ValueError(
            "counter <= 0"
        )

    return chain(
        secret,
        counter - 1
    )
def format_chain_trace(
    secret: str,
    steps: int,
    *,
    show_secret=False,
    show_full_hash=False,
    head=5,
    tail=5
):

    lines = []

    if show_secret:
        lines.append(
            f"Seed: {secret}"
        )
    else:
        lines.append(
            "Seed: ***"
        )

    h = secret

    show_all = (
        steps <= head + tail + 2
    )

    lines.append(
        f"H^0 = {h}"
    )

    for i in range(
        1,
        steps + 1
    ):

        h = sha256(h)

        if (
            show_all
            or i <= head
            or i > steps - tail
        ):

            value = (
                h
                if show_full_hash
                else h[:16] + "..."
            )

            lines.append(
                f"H^{i} = {value}"
            )

        elif i == head + 1:

            lines.append(
                "..."
            )

    return (
        h,
        "\n".join(lines)
    )