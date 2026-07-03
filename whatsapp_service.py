import os
import sys
import re

class WhatsAppService:
    def __init__(self, account_sid=None, auth_token=None, from_number=None):
        self.account_sid = account_sid or os.getenv("TWILIO_ACCOUNT_SID")
        self.auth_token = auth_token or os.getenv("TWILIO_AUTH_TOKEN")
        self.from_number = from_number or os.getenv("TWILIO_WHATSAPP_NUMBER")
        
        # Twilio API ile gerçek gönderim yapılandırılmış mı?
        self.is_configured = bool(self.account_sid and self.auth_token and self.from_number)
        
    def send_message(self, to_phone, message, to_name=None):
        """
        WhatsApp mesajı gönderir. Eğer Twilio ayarları eksikse, işlemi simüle eder ve konsola yazdırır.
        """
        # HTML taglerini temizleyelim (WhatsApp için düz metin yapalım)
        clean_message = re.sub(r'<[^>]*>', '', message)
        # Birden fazla boşluk ve yeni satırları düzeltelim
        clean_message = "\n".join(line.strip() for line in clean_message.split("\n") if line.strip())
        
        display_name = f"{to_name} ({to_phone})" if to_name else to_phone
        print(f"\n--- [WHATSAPP GÖNDERİLİYOR] ---")
        print(f"Kime: {display_name}")
        print(f"Mesaj: {clean_message}")
        print(f"--------------------------------\n")
        
        if not self.is_configured:
            return {
                "status": "mock",
                "message": "WhatsApp simüle edildi (Arayüzde gösteriliyor). Twilio ayarları eksik.",
                "to": to_phone,
                "to_name": to_name,
                "body": clean_message
            }
            
        try:
            from twilio.rest import Client
            
            # WhatsApp formatını doğrula (whatsapp:+90... şeklinde olmalı)
            from_whatsapp = self.from_number if self.from_number.startswith("whatsapp:") else f"whatsapp:{self.from_number}"
            to_whatsapp = to_phone if to_phone.startswith("whatsapp:") else f"whatsapp:{to_phone}"
            
            client = Client(self.account_sid, self.auth_token)
            msg = client.messages.create(
                body=clean_message,
                from_=from_whatsapp,
                to=to_whatsapp
            )
            
            print(f"WhatsApp mesajı {to_phone} numarasına başarıyla gönderildi. SID: {msg.sid}")
            return {
                "status": "sent",
                "message": f"WhatsApp Twilio ile gönderildi. SID: {msg.sid}",
                "to": to_phone,
                "to_name": to_name,
                "body": clean_message
            }
        except Exception as e:
            error_msg = f"WhatsApp gönderim hatası: {str(e)}"
            print(error_msg, file=sys.stderr)
            return {
                "status": "error",
                "message": f"WhatsApp Gönderim Başarısız: {str(e)}. Mesaj konsola loglandı.",
                "to": to_phone,
                "to_name": to_name,
                "body": clean_message
            }

if __name__ == "__main__":
    service = WhatsAppService()
    res = service.send_message("+905551112233", "Merhaba, bu bir test mesajıdır.", "Hasan Süsler")
    print(res)
