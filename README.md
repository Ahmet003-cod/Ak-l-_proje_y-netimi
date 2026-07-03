# 🚀 FinManager: AI Proje Yöneticisi & Simülasyon Paneli

FinManager, proje planlama, takip ve ekip yönetim süreçlerini otomatikleştiren, **GPT-4o-mini** ve gerçek zamanlı **E-Posta (SMTP) & WhatsApp (Twilio)** iletişim kanallarını entegre kullanan yapay zeka destekli bir proje takip simülatörüdür.

Bu sistem, yüklenen bir PDF proje planını otomatik olarak analiz eder, zaman ölçekli bir simülasyon başlatır ve aşamalara göre ekibe otomatik bildirimler gönderip onlardan gelen yanıtları analiz ederek proje durumunu günceller.

---

## 🌟 Öne Çıkan Özellikler

- **📄 PDF Plan Ayrıştırma (LLM & Regex):** Yüklenen proje planındaki aşamaları, görev tanımlarını, başlangıç/bitiş zamanlarını ve görevlileri otomatik olarak tespit eder.
- **⏱️ Hız Ayarlı Zaman Simülasyonu:** 1x (gerçek zaman) ile 120x (hızlandırılmış) arasında değişen ölçekle projenin günlerce sürecek sürecini dakikalar içinde simüle edip gözlemlemenizi sağlar.
- **🤖 Otonom Yapay Zeka Proje Yöneticisi (AI Agent):**
  - Yeni başlayan görevler için çalışanlara bilgilendirme ve motivasyon mesajı gönderir.
  - Görev sürelerinin bitimine doğru durum kontrolü (Check-in) yapar.
  - Planlanan zamanı aşan gecikmiş görevler için uyarılar gönderir.
  - Proje başarıyla bittiğinde tüm ekibe tebrik/kutlama mesajı iletir.
- **✉️ Çift Kanallı Bildirim Sistemi (E-Posta & WhatsApp):**
  - **SMTP:** Ekip üyelerinin e-postalarına gerçek bildirimler gönderir.
  - **Twilio WhatsApp API:** Doğrudan çalışanların WhatsApp hatlarına mesaj iletir.
  - **Simülasyon Modu (Mock):** Herhangi bir ücretli API/SMTP ayarı yapılmadan lokalde tamamen ücretsiz olarak mailleri ve WhatsApp mesajlarını arayüzde simüle edebilir.
- **💬 Yanıt Simülatörü & Duygu Analizi:** Arayüzdeki simülatör paneli üzerinden çalışanların yapay zeka yöneticisine yanıt vermesini sağlayabilirsiniz. Yapay zeka bu yanıtı analiz ederek:
  - Görevin bittiğini (`completed`), devam ettiğini veya engellendiğini (`stuck`) anlar ve veritabanını günceller.
  - Çalışanın moralini (`High`, `Normal`, `Low`) ölçerek ekip stres durumunu günceller.
  - Çalışana anlık olarak destekleyici bir geri bildirim mesajı iletir.

---

## 🛠️ Teknoloji Yığını (Tech Stack)

- **Backend:** Python, Flask, Threading (Simülasyon Döngüsü)
- **Frontend:** HTML5, CSS3 (Modern Koyu Tema, Akordeon menüler, Dinamik Gantt Şeması ve Canlı Log Terminali), Javascript (Vanilla JS)
- **Yapay Zeka:** OpenAI API (GPT-4o-mini)
- **Entegrasyonlar:** Twilio WhatsApp API, SMTP Protocol

---

## 📂 Proje Yapısı

```text
├── static/
│   ├── css/
│   │   └── style.css            # Modern karanlık tema ve UI stilleri
│   └── js/
│       └── app.js               # Arayüz güncellemeleri, AJAX istekleri ve simülasyon kontrolü
├── templates/
│   └── index.html               # Ana kontrol paneli HTML şablonu
├── email_service.py             # E-posta gönderme (SMTP ve Mock) servisi
├── whatsapp_service.py          # WhatsApp gönderme (Twilio ve Mock) servisi
├── gpt_agent.py                 # GPT-4o-mini analiz ve e-posta taslak ajanı
├── pdf_reader.py                # PDF dosyasından proje planı çıkarma modülü
├── schedeler_gpt_manager.py     # Ana Flask uygulaması ve simülasyon döngüsü
├── .gitignore                   # Git'e eklenmeyecek dosyalar listesi
├── .env_example                 # Örnek çevre değişkenleri dosyası
└── requirements.txt             # Python bağımlılık listesi
```

---

## 🚀 Kurulum ve Çalıştırma

### 1. Gereksinimler
Bilgisayarınızda Python 3.8 veya üzeri bir sürümün kurulu olduğundan emin olun.

### 2. Projeyi Klonlayın
```bash
git clone https://github.com/Ahmet003-cod/Ak-l-_proje_y-netimi.git
cd Ak-l-_proje_y-netimi
```

### 3. Sanal Ortam Oluşturun ve Aktifleştirin
**Windows için:**
```bash
python -m venv venv
.\venv\Scripts\activate
```
**macOS/Linux için:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Bağımlılıkları Yükleyin
```bash
pip install -r requirements.txt
```

### 5. Yapılandırma (`.env`) Ayarları
`.env_example` dosyasının adını `.env` olarak değiştirin ve ilgili anahtarları doldurun:
```env
# OpenAI API Key
OPENAI_API_KEY=sk-proj-YOUR_OPENAI_KEY

# SMTP E-posta Ayarları (Opsiyonel)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# Twilio WhatsApp Ayarları (Opsiyonel)
TWILIO_ACCOUNT_SID=ACxxxx...
TWILIO_AUTH_TOKEN=xxxx...
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
```

### 6. Uygulamayı Başlatın
```bash
python schedeler_gpt_manager.py
```
Uygulama çalıştıktan sonra tarayıcınızdan **`http://localhost:5000`** adresine giderek kontrol paneline erişebilirsiniz.

---

## 🔒 Güvenlik Notu

Projedeki `.env` dosyası **hiçbir şekilde GitHub'a gönderilmemelidir**. Projede yer alan `.gitignore` dosyası bu güvenliği otomatik olarak sağlayacak şekilde yapılandırılmıştır. API anahtarlarınızı paylaşmak yerine her zaman `.env_example` dosyasını referans gösteriniz.
