from __future__ import annotations

import customtkinter as ctk
from tkinter import messagebox

from config import (
    DEFAULT_N,
    DEBUG,
    DEBUG_SHOW_SECRET,
    DEBUG_SHOW_FULL_HASH,
    DEBUG_HEAD,
    DEBUG_TAIL
)

from crypto import (
    chain_top,
    otp_for_counter,
    format_chain_trace
)

from api import (
    register,
    challenge,
    login,
    renew_chain
)


class LamportClient(ctk.CTk):

    def __init__(self):

        super().__init__()

        self.title("Lamport OTP Client")
        self.geometry("1000x700")
        self.resizable(False, False)

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.build_ui()

    def build_ui(self):

        title = ctk.CTkLabel(
            self,
            text="Lamport OTP Authentication",
            font=("Arial", 28, "bold")
        )
        title.pack(pady=15)

        self.info_label = ctk.CTkLabel(
            self,
            text="Counter: -",
            font=("Arial", 16)
        )
        self.info_label.pack(pady=5)

        frame = ctk.CTkFrame(self)
        frame.pack(pady=10)

        self.username_entry = ctk.CTkEntry(
            frame,
            width=350,
            placeholder_text="Username"
        )
        self.username_entry.pack(pady=10)

        self.secret_entry = ctk.CTkEntry(
            frame,
            width=350,
            placeholder_text="Secret S",
            show="*"
        )
        self.secret_entry.pack(pady=10)

        self.n_entry = ctk.CTkEntry(
            frame,
            width=350
        )
        self.n_entry.insert(0, str(DEFAULT_N))
        self.n_entry.pack(pady=10)

        button_frame = ctk.CTkFrame(frame)
        button_frame.pack(pady=15)

        self.register_btn = ctk.CTkButton(
            button_frame,
            text="Register",
            width=150,
            command=self.register_user
        )
        self.register_btn.grid(row=0, column=0, padx=10)

        self.login_btn = ctk.CTkButton(
            button_frame,
            text="Login",
            width=150,
            command=self.login_user
        )
        self.login_btn.grid(row=0, column=1, padx=10)

        self.rekey_btn = ctk.CTkButton(
            button_frame,
            text="Re-Key",
            width=150,
            command=self.rekey
        )
        self.rekey_btn.grid(row=0, column=2, padx=10)

        self.output = ctk.CTkTextbox(
            self,
            width=900,
            height=350
        )
        self.output.pack(pady=20)

    def log(self, text: str):

        self.output.insert(
            "end",
            text + "\n"
        )

        self.output.see("end")

    def clear_log(self):

        self.output.delete(
            "1.0",
            "end"
        )

    def get_input(self):

        username = (
            self.username_entry
            .get()
            .strip()
        )

        secret = (
            self.secret_entry
            .get()
        )

        try:

            n = int(
                self.n_entry
                .get()
                .strip()
            )

        except ValueError:

            messagebox.showerror(
                "Error",
                "N phải là số nguyên"
            )

            return None

        if not username:

            messagebox.showerror(
                "Error",
                "Username rỗng"
            )

            return None

        if not secret:

            messagebox.showerror(
                "Error",
                "Secret rỗng"
            )

            return None

        return (
            username,
            secret,
            n
        )

    def update_counter(self, username):

        try:

            r = challenge(username)

            if r.status_code == 200:

                counter = (
                    r.json()["counter"]
                )

                self.info_label.configure(
                    text=f"Counter: {counter}"
                )

            else:

                self.info_label.configure(
                    text="Counter: -"
                )

        except Exception:

            self.info_label.configure(
                text="Counter: -"
            )

    def register_user(self):

        values = self.get_input()

        if not values:
            return

        username, secret, n = values

        try:

            verifier, trace = (
                format_chain_trace(
                    secret,
                    n,
                    show_secret=DEBUG_SHOW_SECRET,
                    show_full_hash=DEBUG_SHOW_FULL_HASH,
                    head=DEBUG_HEAD,
                    tail=DEBUG_TAIL
                )
            )

            if DEBUG:

                self.log(
                    "\n===== REGISTER ====="
                )

                self.log(trace)

            r = register(
                username,
                verifier,
                n
            )

            self.log(
                str(r.json())
            )

            self.update_counter(
                username
            )

        except Exception as ex:

            messagebox.showerror(
                "Error",
                str(ex)
            )

    def login_user(self):

        values = self.get_input()

        if not values:
            return

        username, secret, _ = values

        try:

            challenge_res = challenge(
                username
            )

            if challenge_res.status_code != 200:

                self.log(
                    str(
                        challenge_res.json()
                    )
                )

                return

            counter = (
                challenge_res
                .json()["counter"]
            )

            if DEBUG:

                otp, trace = (
                    format_chain_trace(
                        secret,
                        counter - 1,
                        show_secret=DEBUG_SHOW_SECRET,
                        show_full_hash=DEBUG_SHOW_FULL_HASH,
                        head=DEBUG_HEAD,
                        tail=DEBUG_TAIL
                    )
                )

                self.log(
                    "\n===== LOGIN ====="
                )

                self.log(trace)

            else:

                otp = otp_for_counter(
                    secret,
                    counter
                )

            login_res = login(
                username,
                otp
            )

            self.log(
                str(
                    login_res.json()
                )
            )

            self.update_counter(
                username
            )

        except Exception as ex:

            messagebox.showerror(
                "Error",
                str(ex)
            )

    def rekey(self):

        values = self.get_input()

        if not values:
            return

        username, secret, n = values

        try:

            challenge_res = challenge(
                username
            )

            if challenge_res.status_code != 200:

                self.log(
                    str(
                        challenge_res.json()
                    )
                )

                return

            counter = (
                challenge_res
                .json()["counter"]
            )

            otp = otp_for_counter(
                secret,
                counter
            )

            new_secret = (
                secret + "_NEW"
            )

            new_hash, trace = (
                format_chain_trace(
                    new_secret,
                    n,
                    show_secret=DEBUG_SHOW_SECRET,
                    show_full_hash=DEBUG_SHOW_FULL_HASH,
                    head=DEBUG_HEAD,
                    tail=DEBUG_TAIL
                )
            )

            if DEBUG:

                self.log(
                    "\n===== REKEY ====="
                )

                self.log(trace)

            renew_res = renew_chain(
                username,
                otp,
                new_hash,
                n
            )

            self.log(
                str(
                    renew_res.json()
                )
            )

            if renew_res.status_code == 200:

                messagebox.showinfo(
                    "Re-Key",
                    (
                        "Secret mới:\n\n"
                        + new_secret
                    )
                )

            self.update_counter(
                username
            )

        except Exception as ex:

            messagebox.showerror(
                "Error",
                str(ex)
            )


if __name__ == "__main__":

    app = LamportClient()
    app.mainloop()

