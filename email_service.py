import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
import sys

class EmailService:
    def __init__(self, smtp_server=None, smtp_port=None, username=None, password=None, sender_email=None):
        self.smtp_server = smtp_server or os.getenv("SMTP_SERVER")
        self.smtp_port = int(smtp_port) if smtp_port else int(os.getenv("SMTP_PORT", "587"))
        self.username = username or os.getenv("SMTP_USERNAME")
        self.password = password or os.getenv("SMTP_PASSWORD")
        self.sender_email = sender_email or os.getenv("SMTP_SENDER_EMAIL")
        
        # Gerçek mail gönderimi yapılandırılmış mı?
        self.is_configured = bool(self.smtp_server and self.username and self.password and self.sender_email)
        
    def send_email(self, to_email, subject, content_html, content_text=None, to_name=None):
        """
        E-posta gönderir. Eğer SMTP ayarları eksikse, işlemi simüle eder ve konsola yazdırır.
        """
        if not content_text:
            content_text = content_html  # Fallback

        display_name = f"{to_name} <{to_email}>" if to_name else to_email
        print(f"\n--- [E-POSTA GÖNDERİLİYOR] ---")
        print(f"Kime: {display_name}")
        print(f"Konu: {subject}")
        print(f"İçerik:\n{content_text}")
        print(f"-------------------------------\n")

        # SMTP Ayarları yoksa Simülasyon modunda çalıştır
        if not self.is_configured:
            return {
                "status": "mock",
                "message": "E-posta simüle edildi (Arayüzde gösteriliyor). SMTP ayarları eksik.",
                "to": to_email,
                "to_name": to_name,
                "subject": subject,
                "body": content_html
            }

        try:
            # MIME mesajı oluştur
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = self.sender_email
            msg["To"] = to_email

            part1 = MIMEText(content_text, "plain", "utf-8")
            part2 = MIMEText(content_html, "html", "utf-8")

            msg.attach(part1)
            msg.attach(part2)

            # SMTP Bağlantısı kur
            # SSL/TLS kontrolü port numarasına göre varsayılan ayarlanabilir
            if self.smtp_port == 465:
                server = smtplib.SMTP_SSL(self.smtp_server, self.smtp_port)
            else:
                server = smtplib.SMTP(self.smtp_server, self.smtp_port)
                server.starttls()

            server.login(self.username, self.password)
            server.sendmail(self.sender_email, to_email, msg.as_string())
            server.quit()
            
            print(f"E-posta {to_email} adresine SMTP üzerinden başarıyla gönderildi.")
            return {
                "status": "sent",
                "message": "E-posta SMTP ile gönderildi.",
                "to": to_email,
                "to_name": to_name,
                "subject": subject,
                "body": content_html
            }
        except Exception as e:
            error_msg = f"E-posta gönderim hatası: {str(e)}"
            print(error_msg, file=sys.stderr)
            return {
                "status": "error",
                "message": f"SMTP Gönderim Başarısız: {str(e)}. E-posta konsola loglandı.",
                "to": to_email,
                "to_name": to_name,
                "subject": subject,
                "body": content_html
            }

if __name__ == "__main__":
    # Test
    service = EmailService()
    res = service.send_email("test@example.com", "Test Konusu", "Merhaba <b>Dünya</b>!", "Merhaba Dünya!")
    print(res)
