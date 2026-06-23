"""
Lamport OTP Academic Server

Chỉ triển khai:
- Register
- Challenge
- Login
- Re-Key

Bám sát Lamport OTP nguyên thủy
"""

from __future__ import annotations

from flask import (
    Flask,
    jsonify,
    request
)

from config import (
    BIND_HOST,
    PORT,
    MIN_N,
    MAX_N,
    REKEY_THRESHOLD
)

from crypto import (
    sha256,
    valid_hash,
    secure_compare
)

from database import (
    load_users,
    save_users,
    LOCK
)

app = Flask(__name__)


def error(
    message: str,
    code: int
):
    return (
        jsonify(
            {"error": message}
        ),
        code
    )


def require(
    data: dict,
    *fields
):
    """
    Kiểm tra trường bắt buộc
    """

    for field in fields:

        if data.get(field) in (
            None,
            ""
        ):

            return error(
                f"Thiếu trường: {field}",
                400
            )

    return None


def parse_n(
    value
):
    """
    Kiểm tra N
    """

    try:

        n = int(value)

        if (
            MIN_N
            <= n
            <= MAX_N
        ):
            return n

    except (
        TypeError,
        ValueError
    ):
        pass

    return None


@app.post("/register")
def register():

    data = (
        request.get_json(
            silent=True
        )
        or {}
    )

    err = require(
        data,
        "username",
        "current_hash",
        "N"
    )

    if err:
        return err

    username = str(
        data["username"]
    ).strip()

    current_hash = str(
        data["current_hash"]
    ).strip().lower()

    if not username:

        return error(
            "Username rỗng",
            400
        )

    if not valid_hash(
        current_hash
    ):

        return error(
            "Hash không hợp lệ",
            400
        )

    n = parse_n(
        data["N"]
    )

    if n is None:

        return error(
            "N không hợp lệ",
            400
        )

    with LOCK:

        users = load_users()

        if username in users:

            return error(
                "Username đã tồn tại",
                409
            )

        users[username] = {

            "current_hash":
                current_hash,

            "counter":
                n,

            "N":
                n
        }

        save_users(
            users
        )

    return jsonify({

        "message":
            "Đăng ký thành công",

        "counter":
            n

    }), 201


@app.post("/challenge")
def challenge():

    data = (
        request.get_json(
            silent=True
        )
        or {}
    )

    username = str(
        data.get(
            "username",
            ""
        )
    ).strip()

    with LOCK:

        user = (
            load_users()
            .get(username)
        )

    if not user:

        return error(
            "Không tìm thấy user",
            404
        )

    return jsonify({

        "counter":
            user["counter"]

    })


@app.post("/login")
def login():

    data = (
        request.get_json(
            silent=True
        )
        or {}
    )

    err = require(
        data,
        "username",
        "otp"
    )

    if err:
        return err

    username = str(
        data["username"]
    ).strip()

    otp = str(
        data["otp"]
    ).strip().lower()

    if not valid_hash(
        otp
    ):

        return error(
            "OTP không hợp lệ",
            401
        )

    with LOCK:

        users = load_users()

        user = users.get(
            username
        )

        if not user:

            return error(
                "Không tìm thấy user",
                404
            )

        counter = int(
            user["counter"]
        )

        if counter <= 0:

            return error(
                "Chuỗi OTP đã hết",
                403
            )

        expected = (
            user["current_hash"]
        )

        received = sha256(
            otp
        )

        if not secure_compare(
            received,
            expected
        ):

            return error(
                "OTP không hợp lệ",
                401
            )

        user["current_hash"] = otp

        user["counter"] = (
            counter - 1
        )

        save_users(
            users
        )

    return jsonify({

        "message":
            "Đăng nhập thành công",

        "counter":
            counter - 1

    })


@app.post("/renew_chain")
def renew_chain():

    data = (
        request.get_json(
            silent=True
        )
        or {}
    )

    err = require(
        data,
        "username",
        "otp",
        "new_hash",
        "N"
    )

    if err:
        return err

    username = str(
        data["username"]
    ).strip()

    otp = str(
        data["otp"]
    ).strip().lower()

    new_hash = str(
        data["new_hash"]
    ).strip().lower()

    if not valid_hash(
        otp
    ):

        return error(
            "OTP không hợp lệ",
            400
        )

    if not valid_hash(
        new_hash
    ):

        return error(
            "new_hash không hợp lệ",
            400
        )

    n = parse_n(
        data["N"]
    )

    if n is None:

        return error(
            "N không hợp lệ",
            400
        )

    with LOCK:

        users = load_users()

        user = users.get(
            username
        )

        if not user:

            return error(
                "Không tìm thấy user",
                404
            )

        if (
            user["counter"]
            > REKEY_THRESHOLD
        ):

            return error(
                "Chưa được phép Re-Key",
                400
            )

        if not secure_compare(
            sha256(otp),
            user["current_hash"]
        ):

            return error(
                "OTP không hợp lệ",
                401
            )

        user["current_hash"] = (
            new_hash
        )

        user["counter"] = n

        user["N"] = n

        save_users(
            users
        )

    return jsonify({

        "message":
            "Re-Key thành công",

        "counter":
            n

    })


if __name__ == "__main__":

    print(
        f"Lamport Server "
        f"http://{BIND_HOST}:{PORT}"
    )

    app.run(
        host=BIND_HOST,
        port=PORT,
        debug=False
    )