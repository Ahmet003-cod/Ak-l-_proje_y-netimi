import os
import time
import threading
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, render_template, send_from_directory
from dotenv import load_dotenv

# Modüllerimizi içe aktaralım
from pdf_reader import extract_project_plan
from gpt_agent import ProjectAgent
from email_service import EmailService
from whatsapp_service import WhatsAppService

# Çevre değişkenlerini yükle
load_dotenv()

app = Flask(__name__, static_folder='static', template_folder='templates')

# Global Uygulama Durumu (Thread-safe kullanım için lock ile korunacak)
class ProjectState:
    def __init__(self):
        self.lock = threading.Lock()
        self.status = 'idle' # idle, running, paused, finished
        
        # Proje detayları
        self.project_name = ""
        self.project_description = ""
        self.team_members = []
        self.tasks = []
        
        # Simülasyon zamanı
        self.project_start_time = None # datetime
        self.project_end_time = None # datetime
        self.sim_time = None # datetime
        self.speed = 60 # Varsayılan: 60x (1 saniye gerçek zaman = 1 dakika simüle zaman)
        
        # Simülasyon sayaçları
        self.elapsed_sim_seconds = 0
        self.last_update_real_time = None
        
        # Çıktılar
        self.sent_emails = []
        self.sent_whatsapps = []
        self.logs = []
        
        # E-posta servisi ayarları
        self.openai_key = os.getenv("OPENAI_API_KEY", "")
        self.smtp_server = os.getenv("SMTP_SERVER", "")
        self.smtp_port = os.getenv("SMTP_PORT", "587")
        self.smtp_user = os.getenv("SMTP_USERNAME", "")
        self.smtp_pass = os.getenv("SMTP_PASSWORD", "")
        self.smtp_sender = os.getenv("SMTP_SENDER_EMAIL", "")

        # WhatsApp ve İletişim ayarları
        self.twilio_sid = os.getenv("TWILIO_ACCOUNT_SID", "")
        self.twilio_token = os.getenv("TWILIO_AUTH_TOKEN", "")
        self.twilio_number = os.getenv("TWILIO_WHATSAPP_NUMBER", "")
        self.comm_channel = os.getenv("COMM_CHANNEL", "both") # both, email, whatsapp

        # Ajan ve Mail / WhatsApp Servis nesneleri
        self.agent = ProjectAgent()
        self.email_service = EmailService(
            smtp_server=self.smtp_server,
            smtp_port=self.smtp_port,
            username=self.smtp_user,
            password=self.smtp_pass,
            sender_email=self.smtp_sender
        )
        self.whatsapp_service = WhatsAppService(
            account_sid=self.twilio_sid,
            auth_token=self.twilio_token,
            from_number=self.twilio_number
        )

        # Durum kontrol bayrakları (Maillerin mükerrer gitmesini önlemek için)
        self.started_tasks_notified = set() # task_index
        self.checkin_tasks_notified = set() # task_index
        self.overdue_tasks_notified = set() # task_index
        
    def add_log(self, text):
        now_str = datetime.now().strftime("%H:%M:%S")
        sim_str = self.sim_time.strftime("%d.%m.%Y %H:%M:%S") if self.sim_time else "00:00"
        log_entry = f"[{now_str}] (Sim: {sim_str}) {text}"
        self.logs.append(log_entry)
        print(log_entry)

    def send_agent_message(self, member, subject, html, log_desc=None):
        if self.comm_channel in ["email", "both"]:
            res_email = self.email_service.send_email(member["email"], subject, html, to_name=member["name"])
            self.sent_emails.append(res_email)
            if log_desc:
                self.add_log(f"[E-POSTA] {log_desc}")
        if self.comm_channel in ["whatsapp", "both"]:
            res_wa = self.whatsapp_service.send_message(member["phone"], html, to_name=member["name"])
            self.sent_whatsapps.append(res_wa)
            if log_desc:
                log_desc_wa = log_desc.replace("mail", "WhatsApp").replace("e-posta", "WhatsApp").replace("adresine", "numarasına").replace("kişisine", "numarasına")
                self.add_log(f"[WHATSAPP] {log_desc_wa}")

    def init_project(self, plan_data):
        with self.lock:
            self.project_name = plan_data.get("project_name", "Yeni Proje")
            self.project_description = plan_data.get("project_description", "")
            
            # Ekip üyelerini kur
            self.team_members = []
            for i, m in enumerate(plan_data.get("team_members", [])):
                name = m.get("name")
                phone = m.get("phone")
                if not phone:
                    if "hasan" in name.lower():
                        phone = "+905551112233"
                    elif "ahmet" in name.lower():
                        phone = "+905552223344"
                    else:
                        phone = f"+905550000{i+1:02d}"
                self.team_members.append({
                    "name": name,
                    "role": m.get("role", "Ekip Üyesi"),
                    "email": m.get("email", f"{name.lower().replace(' ', '.')}@example.com"),
                    "phone": phone,
                    "responsibilities": m.get("responsibilities", ""),
                    "status": "idle", # idle, working, stuck
                    "morale": 80.0 # Varsayılan yüksek moral
                })
                
            # Görevleri kur ve zaman sıralamasına koy
            self.tasks = []
            raw_tasks = plan_data.get("tasks", [])
            
            for t in raw_tasks:
                try:
                    start_dt = datetime.strptime(t.get("start_time"), "%d.%m.%Y %H:%M")
                    end_dt = datetime.strptime(t.get("end_time"), "%d.%m.%Y %H:%M")
                except ValueError:
                    # Alternatif format denemesi
                    start_dt = datetime.now()
                    end_dt = datetime.now() + timedelta(minutes=5)
                    
                self.tasks.append({
                    "title": t.get("title"),
                    "description": t.get("description", ""),
                    "start_time_dt": start_dt,
                    "end_time_dt": end_dt,
                    "start_time": t.get("start_time"),
                    "end_time": t.get("end_time"),
                    "assigned_to": t.get("assigned_to", []),
                    "status": "not_started" # not_started, in_progress, completed, stuck
                })
            
            # Görevleri tarihe göre sırala
            self.tasks.sort(key=lambda x: x["start_time_dt"])
            
            if self.tasks:
                self.project_start_time = self.tasks[0]["start_time_dt"]
                self.project_end_time = self.tasks[-1]["end_time_dt"]
                self.sim_time = self.project_start_time
            else:
                self.project_start_time = datetime.now()
                self.sim_time = self.project_start_time
                
            self.status = 'idle'
            self.elapsed_sim_seconds = 0
            self.started_tasks_notified.clear()
            self.checkin_tasks_notified.clear()
            self.overdue_tasks_notified.clear()
            self.sent_emails.clear()
            self.logs.clear()
            self.add_log(f"[SİSTEM] Proje '{self.project_name}' başarıyla yüklendi. {len(self.tasks)} görev hazır.")

    def update_config(self, data):
        with self.lock:
            if "openai_key" in data and data["openai_key"]:
                self.openai_key = data["openai_key"]
                os.environ["OPENAI_API_KEY"] = data["openai_key"]
                self.agent = ProjectAgent()
            if "speed" in data:
                self.speed = int(data["speed"])
            if "smtp_server" in data:
                self.smtp_server = data["smtp_server"]
            if "smtp_port" in data:
                self.smtp_port = data["smtp_port"]
            if "smtp_user" in data:
                self.smtp_user = data["smtp_user"]
            if "smtp_pass" in data:
                self.smtp_pass = data["smtp_pass"]
            
            # WhatsApp & İletişim Ayarları
            if "twilio_sid" in data:
                self.twilio_sid = data["twilio_sid"]
            if "twilio_token" in data:
                self.twilio_token = data["twilio_token"]
            if "twilio_number" in data:
                self.twilio_number = data["twilio_number"]
            if "comm_channel" in data:
                self.comm_channel = data["comm_channel"]
            
            # Email servisini yeniden oluştur
            self.email_service = EmailService(
                smtp_server=self.smtp_server,
                smtp_port=self.smtp_port,
                username=self.smtp_user,
                password=self.smtp_pass,
                sender_email=self.smtp_user
            )
            # WhatsApp servisini yeniden oluştur
            self.whatsapp_service = WhatsAppService(
                account_sid=self.twilio_sid,
                auth_token=self.twilio_token,
                from_number=self.twilio_number
            )
            self.add_log("[SİSTEM] Yapılandırma ayarları güncellendi.")

# Tekil state nesnesi
state = ProjectState()

# Arka Plan Simülasyon Thread Fonksiyonu
def simulation_loop():
    global state
    print("Simülasyon döngüsü başlatıldı.")
    
    while True:
        time.sleep(1.0) # Her saniyede bir kontrol et
        
        with state.lock:
            if state.status != 'running':
                state.last_update_real_time = None
                continue
                
            now_real = time.time()
            if state.last_update_real_time is None:
                state.last_update_real_time = now_real
                continue
                
            # Geçen gerçek süreyi hesapla
            real_delta = now_real - state.last_update_real_time
            state.last_update_real_time = now_real
            
            # Hız çarpanına göre simüle süreyi ekle
            sim_delta_seconds = real_delta * state.speed
            state.elapsed_sim_seconds += sim_delta_seconds
            
            # Simüle zamanı güncelle
            state.sim_time = state.project_start_time + timedelta(seconds=state.elapsed_sim_seconds)
            
            # Görev kontrolü ve AI Ajan tetikleme
            all_completed = True
            
            for idx, task in enumerate(state.tasks):
                # 1. Görev Başlangıcı Kontrolü
                if state.sim_time >= task["start_time_dt"] and task["status"] == "not_started":
                    task["status"] = "in_progress"
                    state.add_log(f"[SİSTEM] '{task['title']}' görevi başladı.")
                    
                    # Görevlilere e-posta gönder ve çalışıyor durumuna getir
                    for member_name in task["assigned_to"]:
                        member = next((m for m in state.team_members if m["name"] == member_name), None)
                        if member:
                            member["status"] = "working"
                            
                            # Görev başlama maili taslağı hazırla
                            subj, html = state.agent.draft_task_start_email(
                                person_name=member["name"],
                                role=member["role"],
                                task_title=task["title"],
                                task_description=task["description"]
                            )
                            
                            state.send_agent_message(member, subj, html, f"{member['name']} adresine yeni görev maili gönderildi: '{subj}'")
                    
                    state.started_tasks_notified.add(idx)

                # 2. Görev Süresi Ortası / Durum Kontrolü
                duration = (task["end_time_dt"] - task["start_time_dt"]).total_seconds()
                halfway_time = task["start_time_dt"] + timedelta(seconds=duration * 0.7) # %70 süre geçince
                
                if state.sim_time >= halfway_time and task["status"] == "in_progress" and idx not in state.checkin_tasks_notified:
                    state.add_log(f"[SİSTEM] '{task['title']}' görevinin süresi bitmek üzere. AI Ajan durum kontrolü yapıyor.")
                    
                    for member_name in task["assigned_to"]:
                        member = next((m for m in state.team_members if m["name"] == member_name), None)
                        if member:
                            # Kalan süre yazısı
                            remaining_mins = max(1, int((task["end_time_dt"] - state.sim_time).total_seconds() / 60))
                            
                            subj, html = state.agent.draft_task_checkin_email(
                                person_name=member["name"],
                                task_title=task["title"],
                                time_remaining_str=f"{remaining_mins} dakika"
                            )
                            
                            state.send_agent_message(member, subj, html, f"{member['name']} adresine durum kontrol maili gönderildi.")
                            
                    state.checkin_tasks_notified.add(idx)
                    
                # 3. Görev Gecikme Kontrolü (Overdue)
                if state.sim_time > task["end_time_dt"] and task["status"] in ["in_progress", "stuck"] and idx not in state.overdue_tasks_notified:
                    state.add_log(f"[UYARI] '{task['title']}' görevi planlanan zamanı aştı! ({task['end_time']})")
                    
                    for member_name in task["assigned_to"]:
                        member = next((m for m in state.team_members if m["name"] == member_name), None)
                        if member:
                            # Moral düşür
                            member["morale"] = max(20.0, member["morale"] - 15)
                            member["status"] = "stuck"
                            
                            subj, html = state.agent.draft_motivational_email(
                                person_name=member["name"],
                                message_type="overdue_warning"
                            )
                            state.send_agent_message(member, subj, html, f"Gecikme nedeniyle {member['name']} kişisine moral destek maili gönderildi.")
                            
                    state.overdue_tasks_notified.add(idx)

                # Tüm görevlerin bitip bitmediğini izle
                if task["status"] != "completed":
                    all_completed = False
            
            # Eğer tüm görevler bittiyse simülasyonu sonlandır
            if all_completed and len(state.tasks) > 0:
                state.status = 'finished'
                state.add_log("[BAŞARILI] Projedeki tüm görevler tamamlandı! Tebrikler, proje başarıyla bitti. 🎉")
                
                # Herkese kutlama maili gönder
                for member in state.team_members:
                    member["status"] = "idle"
                    member["morale"] = min(100.0, member["morale"] + 20) # Moralleri yükselt
                    
                    subj = "🎉 Tebrikler! FinAjan Projemizi Başarıyla Bitirdik!"
                    html = f"""
                    <p>Merhaba <strong>{member['name']}</strong>,</p>
                    <p>Harika haber! AI Proje Yöneticisi olarak takip ettiğim tüm görevleri başarıyla bitirdiğinizi bildirmekten mutluluk duyuyorum.</p>
                    <p>Gösterdiğiniz olağanüstü performans ve özveri için teşekkür ederim. Emeğinize sağlık!</p>
                    <br>
                    <p>Saygılarımla,<br><strong>AI Proje Yöneticisi</strong></p>
                    """
                    state.send_agent_message(member, subj, html)
                
                state.add_log("[SİSTEM] Ekibe kutlama mailleri başarıyla gönderildi.")


# ---------------- API ENDPOINTS ----------------

@app.route('/')
def index():
    return render_template('index.html')

# Flask static folder'da CSS/JS erişimi için fallback
@app.route('/static/<path:path>')
def send_static(path):
    return send_from_directory('static', path)

@app.route('/api/state', methods=['GET'])
def get_state():
    with state.lock:
        # İlerleme yüzdesini hesapla
        completed_tasks = sum(1 for t in state.tasks if t["status"] == "completed")
        progress = (completed_tasks / len(state.tasks) * 100) if state.tasks else 0
        
        # Simüle zaman stringi
        sim_time_str = state.sim_time.strftime("%d.%m.%Y %H:%M") if state.sim_time else "Plan bekleniyor"
        
        # Geçen süre stringi
        elapsed_min = int(state.elapsed_sim_seconds / 60)
        elapsed_sec = int(state.elapsed_sim_seconds % 60)
        elapsed_str = f"{elapsed_min:02d}:{elapsed_sec:02d}"
        
        # Görevlerden datetime objelerini çıkarıp döndür (JSON serialize edilebilmesi için)
        serialized_tasks = []
        for t in state.tasks:
            serialized_tasks.append({
                "title": t["title"],
                "description": t["description"],
                "start_time": t["start_time"],
                "end_time": t["end_time"],
                "assigned_to": t["assigned_to"],
                "status": t["status"]
            })
            
        return jsonify({
            "status": state.status,
            "project_name": state.project_name,
            "project_description": state.project_description,
            "team_members": state.team_members,
            "tasks": serialized_tasks,
            "sim_time_str": sim_time_str,
            "elapsed_time_str": elapsed_str,
            "progress_percent": progress,
            "sent_emails": state.sent_emails,
            "sent_whatsapps": state.sent_whatsapps,
            "logs": state.logs[-40:], # Sadece son 40 logu gönder
            "speed": state.speed,
            "comm_channel": state.comm_channel,
            "twilio_sid": state.twilio_sid,
            "twilio_number": state.twilio_number
        })

@app.route('/api/upload-pdf', methods=['POST'])
def upload_pdf():
    if 'pdf' not in request.files:
        return jsonify({"status": "error", "message": "Dosya gönderilmedi."}), 400
        
    file = request.files['pdf']
    if file.filename == '':
        return jsonify({"status": "error", "message": "Boş dosya ismi."}), 400
        
    if file and file.filename.endswith('.pdf'):
        temp_path = os.path.join(os.getcwd(), "temp_uploaded_plan.pdf")
        try:
            file.save(temp_path)
            
            # PDF'i ayrıştır
            plan_data = extract_project_plan(temp_path)
            
            # Geçici dosyayı sil
            if os.path.exists(temp_path):
                os.remove(temp_path)
                
            state.init_project(plan_data)
            return jsonify({"status": "success", "message": "PDF başarıyla yüklendi."})
        except Exception as e:
            if os.path.exists(temp_path):
                os.remove(temp_path)
            return jsonify({"status": "error", "message": f"Ayrıştırma hatası: {str(e)}"}), 500
            
    return jsonify({"status": "error", "message": "Sadece PDF yükleyebilirsiniz."}), 400

@app.route('/api/start', methods=['POST'])
def start():
    with state.lock:
        if not state.tasks:
            return jsonify({"status": "error", "message": "Lütfen önce bir proje planı yükleyin."}), 400
            
        if state.status in ['idle', 'paused']:
            state.status = 'running'
            state.last_update_real_time = time.time()
            state.add_log("[SİSTEM] AI Proje Yöneticisi başlatıldı.")
            return jsonify({"status": "success"})
        return jsonify({"status": "error", "message": "Simülasyon zaten çalışıyor veya tamamlandı."})

@app.route('/api/pause', methods=['POST'])
def pause():
    with state.lock:
        if state.status == 'running':
            state.status = 'paused'
            state.add_log("[SİSTEM] Simülasyon duraklatıldı.")
            return jsonify({"status": "success"})
        return jsonify({"status": "error", "message": "Simülasyon çalışmıyor."})

@app.route('/api/reset', methods=['POST'])
def reset():
    with state.lock:
        # Görevleri başlangıç durumuna döndür
        for t in state.tasks:
            t["status"] = "not_started"
        for m in state.team_members:
            m["status"] = "idle"
            m["morale"] = 80.0
            
        state.status = 'idle'
        state.elapsed_sim_seconds = 0
        state.sim_time = state.project_start_time
        state.started_tasks_notified.clear()
        state.checkin_tasks_notified.clear()
        state.overdue_tasks_notified.clear()
        state.sent_emails.clear()
        state.logs.clear()
        state.add_log("[SİSTEM] Simülasyon sıfırlandı. Yeniden başlatmaya hazır.")
        return jsonify({"status": "success"})

@app.route('/api/config', methods=['POST'])
def config():
    data = request.json or {}
    state.update_config(data)
    return jsonify({"status": "success"})

@app.route('/api/reply', methods=['POST'])
def reply():
    data = request.json or {}
    sender_name = data.get("sender_name")
    text = data.get("text")
    
    if not sender_name or not text:
        return jsonify({"status": "error", "message": "Gönderici veya mesaj içeriği eksik."}), 400
        
    with state.lock:
        member = next((m for m in state.team_members if m["name"] == sender_name), None)
        if not member:
            return jsonify({"status": "error", "message": "Ekip üyesi bulunamadı."}), 404
            
        # Çalışanın şu anki aktif görevini bul
        active_task = None
        for task in state.tasks:
            if task["status"] in ["in_progress", "stuck"] and sender_name in task["assigned_to"]:
                active_task = task
                break
                
        if not active_task:
            # Aktif görevi yoksa genel bir yanıt logla
            state.add_log(f"[E-POSTA] {sender_name}: '{text}' (Aktif görevi yok)")
            return jsonify({"status": "success", "message": "Cevap alındı fakat aktif bir görevi yok."})
            
        state.add_log(f"[E-POSTA] {sender_name} -> AI: '{text}' (Görev: {active_task['title']})")
        
        # Yanıtı analiz et
        analysis = state.agent.analyze_reply(text, sender_name, active_task["title"])
        
        # Analize göre durum güncelle
        completed = analysis.get("completed")
        morale_status = analysis.get("morale")
        ai_feedback = analysis.get("ai_response_feedback")
        
        # Görev durumu güncelleme
        if completed is True:
            active_task["status"] = "completed"
            member["status"] = "idle"
            state.add_log(f"[BAŞARILI] {sender_name} '{active_task['title']}' görevini başarıyla bitirdiğini doğruladı!")
        elif completed == "stuck":
            active_task["status"] = "stuck"
            member["status"] = "stuck"
            state.add_log(f"[BLOKAJ] {sender_name} '{active_task['title']}' görevinde ENGEL yaşadı!")
        else:
            # Görev devam ediyor
            member["status"] = "working"
            
        # Moral güncelleme
        if morale_status == "High":
            member["morale"] = min(100.0, member["morale"] + 15)
        elif morale_status == "Low":
            member["morale"] = max(10.0, member["morale"] - 20)
        else:
            # Normal: Stabil tut veya hafif artır
            member["morale"] = min(100.0, max(40.0, member["morale"]))
            
        # Çalışana AI yanıtını mail olarak gönder
        subj = f"RE: {active_task['title']}"
        html = f"""
        <p>Merhaba <strong>{sender_name}</strong>,</p>
        <p>{ai_feedback}</p>
        <br>
        <p>Saygılarımla,<br><strong>AI Proje Yöneticisi</strong></p>
        """
        state.send_agent_message(member, subj, html, f"{sender_name} kişisine yanıt maili gönderildi: '{ai_feedback}'")
        
        return jsonify({"status": "success"})


# ---------------- MAIN ----------------

if __name__ == "__main__":
    # Simülasyon döngüsünü arka planda başlat
    sim_thread = threading.Thread(target=simulation_loop, daemon=True)
    sim_thread.start()
    
    # Eğer önceden plan.pdf varsa otomatik olarak yükle
    if os.path.exists("plan.pdf"):
        try:
            print("Mevcut plan.pdf otomatik olarak yükleniyor...")
            plan = extract_project_plan("plan.pdf")
            state.init_project(plan)
        except Exception as e:
            print(f"plan.pdf otomatik yükleme hatası: {e}")
            
    # Flask uygulamasını localhost:5000 üzerinden çalıştır
    app.run(host="0.0.0.0", port=5000, debug=False)
