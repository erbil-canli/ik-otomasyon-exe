import base64
import os
import smtplib
import sys
from email.message import EmailMessage
import webview


def get_resource_path(relative_path: str) -> str:
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)


class DesktopApi:
    def _create_smtp_client(self, cfg: dict):
        host = (cfg.get("host") or "").strip()
        port = int(cfg.get("port") or 587)
        security = (cfg.get("security") or "STARTTLS").upper()
        user = (cfg.get("user") or "").strip()
        password = cfg.get("password") or ""

        if not host:
            raise ValueError("SMTP sunucu adresi (Host) boş olamaz.")

        if security == "SSL":
            server = smtplib.SMTP_SSL(host, port, timeout=15)
        else:
            server = smtplib.SMTP(host, port, timeout=15)
            server.ehlo()
            if security == "STARTTLS":
                server.starttls()
                server.ehlo()

        if user and password:
            server.login(user, password)

        return server

    def test_smtp(self, cfg: dict) -> dict:
        try:
            server = self._create_smtp_client(cfg)
            server.quit()
            return {"ok": True, "message": "SMTP bağlantısı ve kimlik doğrulama başarılı."}
        except Exception as exc:
            return {"ok": False, "message": f"SMTP bağlantı hatası: {exc}"}

    def send_email(self, cfg: dict, mail: dict) -> dict:
        try:
            to_addr = (mail.get("to") or "").strip()
            cc_addr = (mail.get("cc") or "").strip()
            subject = mail.get("subject") or ""
            body = mail.get("body") or ""
            attachments = mail.get("attachments") or []

            if not to_addr:
                return {"ok": False, "message": "Alıcı e-posta adresi zorunludur."}

            sender_email = (cfg.get("user") or "").strip()
            sender_name = (cfg.get("fromName") or "").strip()

            msg = EmailMessage()
            msg["From"] = f"{sender_name} <{sender_email}>" if sender_name and sender_email else sender_email
            msg["To"] = to_addr
            if cc_addr:
                msg["Cc"] = cc_addr
            msg["Subject"] = subject
            msg.set_content(body)

            for item in attachments:
                filename = item.get("filename") or "ek.bin"
                b64_data = item.get("base64") or ""
                if b64_data:
                    raw_bytes = base64.b64decode(b64_data)
                    msg.add_attachment(
                        raw_bytes,
                        maintype="application",
                        subtype="octet-stream",
                        filename=filename,
                    )

            server = self._create_smtp_client(cfg)
            server.send_message(msg)
            server.quit()
            return {"ok": True, "message": "E-posta başarıyla gönderildi."}
        except Exception as exc:
            return {"ok": False, "message": f"Gönderim hatası: {exc}"}


if __name__ == "__main__":
    webview.settings["ALLOW_DOWNLOADS"] = True
    html_path = get_resource_path("fazla_calisma_otomasyonu_setcard_belbim-v5_2.html")
    api = DesktopApi()

    webview.create_window(
        title="Fazla Çalışma Formu Otomasyonu (IK-FR-05)",
        url=f"file:///{html_path.replace(os.sep, '/')}",
        width=1360,
        height=850,
        resizable=True,
        js_api=api,
    )
    webview.start()
