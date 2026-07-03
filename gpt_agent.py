import os
import json
from dotenv import load_dotenv

load_dotenv()

class ProjectAgent:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.has_llm = bool(self.api_key)
        
    def _call_llm(self, system_prompt, user_prompt):
        """
        OpenAI API yardımıyla LLM'i çağırır.
        """
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Agent LLM çağrı hatası: {e}")
            return None

    def draft_task_start_email(self, person_name, role, task_title, task_description):
        """
        Yeni bir görev başladığında çalışana motivasyonel bilgilendirme e-postası taslağı hazırlar.
        """
        subject = f"🚀 Yeni Aşama Başladı: {task_title}"
        
        system_prompt = "Sen arkadaş canlısı, destekleyici ve profesyonel bir Yapay Zeka Proje Yöneticisisin. Türkçe yazıyorsun."
        user_prompt = f"""
Çalışan Adı: {person_name}
Rolü: {role}
Başlayan Görev: {task_title}
Görev Açıklaması: {task_description}

Bu görev yeni başladı. Çalışanı bilgilendiren, onun yeteneklerine güvendiğimizi belirten, motive edici ve samimi bir e-posta yaz. 
Kısa, net ve yapıcı olmalıdır. HTML formatında (basit paragraf ve kalın yazılarla) yaz.
        """
        
        if self.has_llm:
            content = self._call_llm(system_prompt, user_prompt)
            if content:
                return subject, content

        # Fallback Template
        content_html = f"""
        <p>Merhaba <strong>{person_name}</strong>,</p>
        <p>Projemizde yeni bir aşamaya geçtik: <strong>{task_title}</strong>.</p>
        <p>Bu aşamadaki görevin: <em>{task_description}</em></p>
        <p>Senin bu konudaki uzmanlığına ve yetkinliğine güvenimiz tam. Harika bir iş çıkaracağından eminiz! 🚀</p>
        <p>Çalışırken herhangi bir blokaj yaşarsan veya yardıma ihtiyacın olursa bana bildirmekten çekinme. İyi çalışmalar!</p>
        <br>
        <p>Saygılarımla,<br><strong>AI Proje Yöneticisi</strong></p>
        """
        return subject, content_html

    def draft_task_checkin_email(self, person_name, task_title, time_remaining_str):
        """
        Görevin bitimine yakın, durum sorgulayan bir e-posta taslağı hazırlar.
        """
        subject = f"⏳ Durum Kontrolü: {task_title}"
        
        system_prompt = "Sen projenin zamanında bitmesini hedefleyen, kibar ama takipçi bir Yapay Zeka Proje Yöneticisisin. Türkçe yazıyorsun."
        user_prompt = f"""
Çalışan Adı: {person_name}
Görev: {task_title}
Kalan Süre: {time_remaining_str}

Görevin bitmesine az bir süre kaldı. Çalışana görevin durumunu (bitti mi, sorun var mı, yardıma ihtiyacı var mı) nazikçe soran bir e-posta yaz. 
Çalışanı baskı altında hissettirmeden durumu öğrenmeye çalış. HTML formatında yaz.
        """
        
        if self.has_llm:
            content = self._call_llm(system_prompt, user_prompt)
            if content:
                return subject, content

        # Fallback Template
        content_html = f"""
        <p>Merhaba <strong>{person_name}</strong>,</p>
        <p><strong>{task_title}</strong> görevi için planlanan sürenin sonuna yaklaşıyoruz. Kalan süre: <strong>{time_remaining_str}</strong>.</p>
        <p>Her şey yolunda mı? Görevi tamamlamak üzere misin yoksa takıldığın bir nokta veya teknik bir blokaj var mı?</p>
        <p>Durum hakkında bana kısa bir bilgi verebilirsen plana göre şekil alabiliriz. Kolay gelsin!</p>
        <br>
        <p>Saygılarımla,<br><strong>AI Proje Yöneticisi</strong></p>
        """
        return subject, content_html

    def draft_motivational_email(self, person_name, message_type="moral_boost"):
        """
        Ekip üyesinin morali düştüğünde veya motivasyon gerektiğinde moral maili hazırlar.
        """
        subject = "🌟 Küçük Bir Hatırlatma: Harika Gidiyorsun!"
        
        system_prompt = "Sen ekibin moralini en üstte tutmaya çalışan empatik, sıcakkanlı bir Yapay Zeka Proje Yöneticisisin. Türkçe yazıyorsun."
        user_prompt = f"""
Çalışan Adı: {person_name}
Amaç: Moral ve motivasyon desteği vermek.

Bu çalışan stresli hissediyor veya moral desteğine ihtiyacı var. Ona yalnız olmadığını, projenin en değerli parçalarından biri olduğunu hatırlatan, aşırı resmi olmayan, içten ve motive edici bir e-posta yaz. HTML formatında yaz.
        """
        
        if self.has_llm:
            content = self._call_llm(system_prompt, user_prompt)
            if content:
                return subject, content

        # Fallback Template
        content_html = f"""
        <p>Merhaba <strong>{person_name}</strong>,</p>
        <p>Son zamanlarda yoğun çalıştığının ve projenin başarısı için elinden geleni yaptığının farkındayım. Yoğun stres altında çalışmak bazen yorucu olabilir, çok normal.</p>
        <p>Sadece senin bu ekip için ne kadar değerli olduğunu hatırlatmak istedim. Gösterdiğin çaba gerçekten çok kıymetli. Kendini çok fazla hırpalama, bir ara verip nefes almayı unutma. 😊</p>
        <p>Eğer hafifletmemi istediğin bir yük varsa veya konuşmak istersen buradayım. Birlikte başaracağız!</p>
        <br>
        <p>Sevgilerle,<br><strong>AI Proje Yöneticisi</strong></p>
        """
        return subject, content_html

    def analyze_reply(self, reply_text, person_name, task_title):
        """
        Çalışandan gelen e-posta yanıtını analiz ederek;
        1. Görevin bittiğini mi (completed: True/False/Stuck)
        2. Çalışanın moralini (morale: High/Normal/Low)
        3. Çalışana yazılacak AI yanıtını
        döndürür.
        """
        system_prompt = "Sen ekip üyelerinin e-postalarını analiz eden ve duruma göre aksiyon alan bir AI Proje Yöneticisisin. Türkçe yazıyorsun."
        
        user_prompt = f"""
Çalışan: {person_name}
Görev: {task_title}
Gelen E-posta Yanıtı: "{reply_text}"

Lütfen bu yanıtı analiz et ve aşağıdaki JSON şablonuna tam uyan bir yanıt döndür. JSON harici hiçbir şey yazma.
JSON Şablonu:
{{
  "completed": true/false/stuck (görev bittiyse true, devam ediyorsa false, bir yerde takıldıysa/blokaj varsa "stuck" yaz),
  "morale": "High" veya "Normal" veya "Low" (çalışanın duygusal/moral durumu stresli, yorgun, şikayetçiyse Low, normalse Normal, heyecanlı/enerjikse High),
  "ai_response_feedback": "Ajanın çalışana vereceği kısa, moral verici veya yönlendirici yanıt mesajı (E-posta veya anlık mesaj olarak)"
}}
        """
        
        if self.has_llm:
            result = self._call_llm(system_prompt, user_prompt)
            if result:
                try:
                    # Markdown kod bloğu temizleme
                    if result.startswith("```json"):
                        result = result[7:]
                    if result.endswith("```"):
                        result = result[:-3]
                    result = result.strip()
                    return json.loads(result)
                except Exception as e:
                    print(f"JSON parsing error in analyze_reply: {e}. Raw response: {result}")
        
        # Fallback Rule-Based Analyzer
        reply_lower = reply_text.lower()
        
        # Görev durumu
        completed = False
        if any(w in reply_lower for w in ["bitti", "tamamlandı", "tamam", "okey", "ok", "hazır", "bitirdim", "hallettim"]):
            completed = True
        elif any(w in reply_lower for w in ["hata", "hata alıyorum", "hata var", "takıldım", "yapamadım", "blokaj", "destek", "yardım"]):
            completed = "stuck"
            
        # Moral durumu
        morale = "Normal"
        if any(w in reply_lower for w in ["yorgun", "stres", "bıktım", "zor", "yetişmeyecek", "sıkıntı", "of", "off", "yoruldum", "kötü"]):
            morale = "Low"
        elif any(w in reply_lower for w in ["harika", "süper", "bomba", "çok iyi", "kolay", "hemen", "hazırım", "motivasyon"]):
            morale = "High"
            
        # AI Yanıt Geri Bildirimi
        if completed == True:
            ai_response = f"Tebrikler {person_name}! Görevi başarıyla tamamlaman harika. Bir sonraki aşamaya geçebiliriz. Emeğine sağlık!"
        elif completed == "stuck":
            ai_response = f"Geçmiş olsun {person_name}, yaşadığın teknik engel için hemen destek olalım. Hatanın detaylarını iletebilir misin veya Ahmet ile bir senkronizasyon yapalım mı?"
        else:
            if morale == "Low":
                ai_response = f"Anlıyorum {person_name}, üzerinde baskı hissetmeni istemem. Eğer planı biraz esnetmek gerekirse bana söyle, moralini yüksek tut, hallederiz!"
            else:
                ai_response = f"Kolay gelsin {person_name}, çalışmaya devam! Yardıma ihtiyacın olursa buradayım."
                
        return {
            "completed": completed,
            "morale": morale,
            "ai_response_feedback": ai_response
        }

if __name__ == "__main__":
    agent = ProjectAgent()
    # Test start mail
    subj, html = agent.draft_task_start_email("Hasan Süsler", "Yazılım Geliştirici", "Çekirdek Geliştirme", "Finansal trend analizi modülünün kodlanması")
    print(subj)
    print(html)
    
    # Test reply analysis
    analysis = agent.analyze_reply("Görevi bitirdim ama çok yoruldum, kafam şişti.", "Hasan Süsler", "Çekirdek Geliştirme")
    print(analysis)
