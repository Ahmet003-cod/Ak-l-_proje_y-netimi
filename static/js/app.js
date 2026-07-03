// State
let lastLogCount = 0;
let lastMailCount = 0;
let lastWhatsAppCount = 0;
let pollingInterval = null;

// DOM Elements
const dropZone = document.getElementById('drop-zone');
const pdfInput = document.getElementById('pdf-input');
const pdfStatus = document.getElementById('pdf-status');
const btnStart = document.getElementById('btn-start');
const btnPause = document.getElementById('btn-pause');
const btnReset = document.getElementById('btn-reset');
const speedSlider = document.getElementById('speed-slider');
const currentSpeedText = document.getElementById('current-speed');
const smtpToggle = document.getElementById('smtp-toggle');
const btnSaveConfig = document.getElementById('btn-save-config');
const replySenderSelect = document.getElementById('reply-sender');
const replyTextArea = document.getElementById('reply-text');
const btnSendReply = document.getElementById('btn-send-reply');
const tasksContainer = document.getElementById('tasks-container');
const teamContainer = document.getElementById('team-container');
const terminalLog = document.getElementById('terminal-log');
const mailsContainer = document.getElementById('mails-container');
const sentMailsCount = document.getElementById('sent-mails-count');
const whatsappsContainer = document.getElementById('whatsapps-container');
const sentWhatsappsCount = document.getElementById('sent-whatsapps-count');
const toastEl = document.getElementById('toast');

// Header info
const projectName = document.getElementById('project-name');
const projectDesc = document.getElementById('project-description');
const simTime = document.getElementById('sim-time');
const elapsedTime = document.getElementById('elapsed-time');
const statusBadge = document.getElementById('status-badge');

// Stats info
const statActiveTask = document.getElementById('stat-active-task');
const statProgress = document.getElementById('stat-progress');
const statMorale = document.getElementById('stat-morale');
const statEmails = document.getElementById('stat-emails');

// Initialize Event Listeners
document.addEventListener('DOMContentLoaded', () => {
    initDragAndDrop();
    initSettingsAccordion();
    initTabs();
    initQuickReplies();
    
    // Control Buttons
    btnStart.addEventListener('click', startSimulation);
    btnPause.addEventListener('click', pauseSimulation);
    btnReset.addEventListener('click', resetSimulation);
    
    // Speed Slider
    speedSlider.addEventListener('input', updateSpeed);
    
    // Configuration Save
    btnSaveConfig.addEventListener('click', saveConfig);
    
    // Reply
    btnSendReply.addEventListener('click', sendReply);
    
    // Start Polling State
    fetchState();
    pollingInterval = setInterval(fetchState, 1000);
});

// Drag & Drop PDF
function initDragAndDrop() {
    dropZone.addEventListener('click', () => pdfInput.click());
    
    pdfInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            uploadPDF(e.target.files[0]);
        }
    });
    
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });
    
    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('dragover');
    });
    
    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
        if (e.dataTransfer.files.length > 0) {
            uploadPDF(e.dataTransfer.files[0]);
        }
    });
}

function uploadPDF(file) {
    pdfStatus.textContent = "Yükleniyor...";
    pdfStatus.style.color = "var(--accent-blue)";
    
    const formData = new FormData();
    formData.append('pdf', file);
    
    fetch('/api/upload-pdf', {
        method: 'POST',
        body: formData
    })
    .then(res => res.json())
    .then(data => {
        if (data.status === 'success') {
            showToast("Plan PDF başarıyla yüklendi ve ayrıştırıldı!");
            pdfStatus.textContent = "Plan yüklendi: " + file.name;
            pdfStatus.style.color = "var(--accent-green)";
            fetchState(); // State'i güncelle
        } else {
            pdfStatus.textContent = "Hata: " + data.message;
            pdfStatus.style.color = "var(--accent-red)";
            showToast("Plan yükleme hatası: " + data.message);
        }
    })
    .catch(err => {
        pdfStatus.textContent = "Yükleme hatası!";
        pdfStatus.style.color = "var(--accent-red)";
        showToast("Sunucuyla iletişim kurulamadı.");
    });
}

// Settings accordion
function initSettingsAccordion() {
    smtpToggle.addEventListener('click', () => {
        const content = document.querySelector('.id-smtp-fields');
        const icon = smtpToggle.querySelector('i');
        if (content.style.display === 'none') {
            content.style.display = 'flex';
            icon.className = 'fa-solid fa-chevron-up';
        } else {
            content.style.display = 'none';
            icon.className = 'fa-solid fa-chevron-down';
        }
    });
    
    const twilioToggle = document.getElementById('twilio-toggle');
    if (twilioToggle) {
        twilioToggle.addEventListener('click', () => {
            const content = document.querySelector('.id-twilio-fields');
            const icon = twilioToggle.querySelector('i');
            if (content.style.display === 'none') {
                content.style.display = 'flex';
                icon.className = 'fa-solid fa-chevron-up';
            } else {
                content.style.display = 'none';
                icon.className = 'fa-solid fa-chevron-down';
            }
        });
    }
}

// Save Config API
function saveConfig() {
    const config = {
        comm_channel: document.getElementById('comm-channel').value,
        twilio_sid: document.getElementById('twilio-sid').value,
        twilio_token: document.getElementById('twilio-token').value,
        twilio_number: document.getElementById('twilio-number').value,
        smtp_server: document.getElementById('smtp-server').value,
        smtp_port: document.getElementById('smtp-port').value,
        smtp_user: document.getElementById('smtp-user').value,
        smtp_pass: document.getElementById('smtp-pass').value
    };
    
    fetch('/api/config', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(config)
    })
    .then(res => res.json())
    .then(data => {
        if (data.status === 'success') {
            showToast("Ayarlar başarıyla kaydedildi!");
        } else {
            showToast("Hata: " + data.message);
        }
    });
}

// Tabs
function initTabs() {
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            
            const tabId = btn.getAttribute('data-tab');
            document.querySelectorAll('.tab-content').forEach(c => c.style.display = 'none');
            document.getElementById(tabId).style.display = 'block';
        });
    });
}

// Quick Replies
function initQuickReplies() {
    document.querySelectorAll('.btn-quick').forEach(btn => {
        btn.addEventListener('click', () => {
            replyTextArea.value = btn.getAttribute('data-text');
        });
    });
}

// Controls
function startSimulation() {
    fetch('/api/start', { method: 'POST' })
    .then(res => res.json())
    .then(data => {
        if (data.status === 'success') {
            showToast("AI Proje Yöneticisi başlatıldı!");
            fetchState();
        } else {
            showToast(data.message);
        }
    });
}

function pauseSimulation() {
    fetch('/api/pause', { method: 'POST' })
    .then(res => res.json())
    .then(data => {
        if (data.status === 'success') {
            showToast("Simülasyon duraklatıldı.");
            fetchState();
        }
    });
}

function resetSimulation() {
    fetch('/api/reset', { method: 'POST' })
    .then(res => res.json())
    .then(data => {
        if (data.status === 'success') {
            showToast("Simülasyon sıfırlandı.");
            terminalLog.innerHTML = `<div class="log-line system-msg">[SİSTEM] AI Proje Yöneticisi sıfırlandı. Yeni plan yükleyebilir veya başlatabilirsiniz.</div>`;
            lastLogCount = 0;
            lastMailCount = 0;
            lastWhatsAppCount = 0;
            fetchState();
        }
    });
}

function updateSpeed() {
    const val = speedSlider.value;
    currentSpeedText.textContent = val + "x" + (val == 60 ? " (Hızlı)" : val == 1 ? " (Gerçek)" : "");
    
    fetch('/api/config', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ speed: parseInt(val) })
    });
}

// Reply Simulator
function sendReply() {
    const sender = replySenderSelect.value;
    const text = replyTextArea.value;
    
    if (!sender) {
        showToast("Lütfen bir ekip üyesi seçin.");
        return;
    }
    if (!text.trim()) {
        showToast("Lütfen yanıt mesajı yazın.");
        return;
    }
    
    btnSendReply.disabled = true;
    
    fetch('/api/reply', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ sender_name: sender, text: text })
    })
    .then(res => res.json())
    .then(data => {
        btnSendReply.disabled = false;
        if (data.status === 'success') {
            showToast("Simüle edilen e-posta yanıtı gönderildi!");
            replyTextArea.value = '';
            fetchState();
        } else {
            showToast("Hata: " + data.message);
        }
    })
    .catch(() => {
        btnSendReply.disabled = false;
        showToast("Sunucuyla iletişim kurulamadı.");
    });
}

// Fetch State from Flask Backend
function fetchState() {
    fetch('/api/state')
    .then(res => res.json())
    .then(state => {
        updateHeader(state);
        updateStats(state);
        updateTasks(state.tasks);
        updateTeam(state.team_members);
        updateLogs(state.logs);
        updateMails(state.sent_emails);
        updateWhatsapps(state.sent_whatsapps);
        updateReplySelectors(state.team_members);
        syncSettings(state);
    })
    .catch(err => {
        console.error("Fetch State Hatası:", err);
    });
}

function updateHeader(state) {
    projectName.textContent = state.project_name || "Proje Planı Bekleniyor";
    projectDesc.textContent = state.project_description || "Lütfen bir plan PDF'i yükleyin.";
    simTime.textContent = state.sim_time_str;
    elapsedTime.textContent = "Geçen Süre: " + state.elapsed_time_str;
    
    // Status Badge
    statusBadge.className = 'badge';
    if (state.status === 'running') {
        statusBadge.classList.add('badge-running');
        statusBadge.textContent = 'Çalışıyor';
        btnStart.disabled = true;
        btnPause.disabled = false;
        btnReset.disabled = false;
        document.body.classList.remove('sim-paused');
    } else if (state.status === 'paused') {
        statusBadge.classList.add('badge-paused');
        statusBadge.textContent = 'Duraklatıldı';
        btnStart.disabled = false;
        btnPause.disabled = true;
        btnReset.disabled = false;
        document.body.classList.add('sim-paused');
    } else if (state.status === 'finished') {
        statusBadge.classList.add('badge-finished');
        statusBadge.textContent = 'Tamamlandı';
        btnStart.disabled = true;
        btnPause.disabled = true;
        btnReset.disabled = false;
        document.body.classList.remove('sim-paused');
    } else {
        statusBadge.classList.add('badge-idle');
        statusBadge.textContent = 'Başlatılmadı';
        btnStart.disabled = (state.tasks.length === 0);
        btnPause.disabled = true;
        btnReset.disabled = true;
        document.body.classList.remove('sim-paused');
    }
    
    // Sync slider value
    if (document.activeElement !== speedSlider) {
        speedSlider.value = state.speed;
        currentSpeedText.textContent = state.speed + "x" + (state.speed == 60 ? " (Hızlı)" : state.speed == 1 ? " (Gerçek)" : "");
    }
}

function updateStats(state) {
    // Active task name
    let activeTask = "-";
    const currentActive = state.tasks.find(t => t.status === 'in_progress');
    if (currentActive) {
        activeTask = currentActive.title;
    } else if (state.status === 'finished') {
        activeTask = "Proje Bitti 🎉";
    }
    statActiveTask.textContent = activeTask;
    statActiveTask.title = activeTask;
    
    // Progress percentage
    statProgress.textContent = Math.round(state.progress_percent) + "%";
    
    // Team Morale
    let avgMorale = "Normal";
    if (state.team_members.length > 0) {
        const total = state.team_members.reduce((sum, m) => sum + m.morale, 0);
        const avg = total / state.team_members.length;
        if (avg >= 75) avgMorale = "🥳 Çok İyi";
        else if (avg >= 50) avgMorale = "😊 İyi / Normal";
        else if (avg >= 30) avgMorale = "😐 Stresli";
        else avgMorale = "😫 Düşük / Blokaj";
    }
    statMorale.textContent = avgMorale;
    
    // Emails
    statEmails.textContent = state.sent_emails.length;
    sentMailsCount.textContent = state.sent_emails.length;
}

function updateTasks(tasks) {
    if (!tasks || tasks.length === 0) {
        tasksContainer.innerHTML = `<div class="no-data">Yüklü görev bulunmuyor.</div>`;
        return;
    }
    
    let html = '';
    tasks.forEach(task => {
        const isActive = task.status === 'in_progress' ? 'active' : '';
        const isCompleted = task.status === 'completed' ? 'completed' : '';
        
        let statusBadgeText = 'Bekliyor';
        let statusClass = 'badge-notstarted';
        if (task.status === 'in_progress') { statusBadgeText = 'Devam Ediyor'; statusClass = 'badge-inprogress'; }
        else if (task.status === 'completed') { statusBadgeText = 'Tamamlandı'; statusClass = 'badge-done'; }
        else if (task.status === 'stuck') { statusBadgeText = 'Teknik Blokaj'; statusClass = 'badge-stuck'; }
        
        const assignees = task.assigned_to.map(name => {
            const initials = name.split(' ').map(n => n[0]).join('');
            return `<div class="assignee-avatar" title="${name}">${initials}</div>`;
        }).join('');
        
        html += `
        <div class="task-item ${isActive} ${isCompleted}">
            <div class="task-header">
                <span class="task-title">${task.title}</span>
                <span class="badge ${statusClass}">${statusBadgeText}</span>
            </div>
            <div class="task-desc">${task.description}</div>
            <div class="task-footer">
                <span class="task-time"><i class="fa-regular fa-clock"></i> ${task.start_time} - ${task.end_time}</span>
                <div class="task-assigned">
                    ${assignees}
                </div>
            </div>
        </div>
        `;
    });
    
    tasksContainer.innerHTML = html;
}

function updateTeam(members) {
    if (!members || members.length === 0) {
        teamContainer.innerHTML = `<div class="no-data">Ekip üyesi tanımlanmamış.</div>`;
        return;
    }
    
    let html = '';
    members.forEach(m => {
        const initials = m.name.split(' ').map(n => n[0]).join('');
        
        // Morale status
        let moraleIcon = '😊';
        if (m.morale >= 80) moraleIcon = '🥳';
        else if (m.morale >= 50) moraleIcon = '😊';
        else if (m.morale >= 30) moraleIcon = '😐';
        else moraleIcon = '😫';
        
        // Morale color
        let moraleColor = 'linear-gradient(to right, #8b5cf6, #3b82f6)';
        if (m.morale < 40) {
            moraleColor = 'linear-gradient(to right, var(--accent-red), var(--accent-orange))';
        } else if (m.morale >= 75) {
            moraleColor = 'linear-gradient(to right, var(--accent-green), var(--accent-blue))';
        }
        
        // Status Badge
        let statusBadgeText = 'Hazır';
        let statusClass = 'badge-notstarted';
        if (m.status === 'working') { statusBadgeText = 'Çalışıyor'; statusClass = 'badge-inprogress'; }
        else if (m.status === 'stuck') { statusBadgeText = 'Engellendi'; statusClass = 'badge-stuck'; }
        
        html += `
        <div class="member-card">
            <div class="member-header">
                <div class="member-avatar">${initials}</div>
                <div class="member-info">
                    <h4>${m.name}</h4>
                    <span>${m.role}</span>
                </div>
            </div>
            <div class="member-morale-container">
                <div class="morale-label">
                    <span>Moral Durumu ${moraleIcon}</span>
                    <span>%${Math.round(m.morale)}</span>
                </div>
                <div class="morale-bar-bg">
                    <div class="morale-bar-fill" style="width: ${m.morale}%; background: ${moraleColor}"></div>
                </div>
            </div>
            <div style="display:flex; justify-content: space-between; align-items:center; margin-top:2px;">
                <span class="badge ${statusClass}">${statusBadgeText}</span>
                <div style="display:flex; flex-direction:column; align-items:flex-end; font-size:10px; color:var(--text-muted); line-height: 1.2; text-align:right;">
                    <span style="text-overflow:ellipsis; overflow:hidden; white-space:nowrap; max-width:100px;">${m.email}</span>
                    <span>${m.phone}</span>
                </div>
            </div>
        </div>
        `;
    });
    
    teamContainer.innerHTML = html;
}

function updateLogs(logs) {
    if (!logs) return;
    if (logs.length === lastLogCount) return; // Değişiklik yoksa render etme
    
    // Yeni eklenen logları yazdır
    for (let i = lastLogCount; i < logs.length; i++) {
        const log = logs[i];
        const p = document.createElement('div');
        p.className = 'log-line';
        
        if (log.includes('[AJAN]')) {
            p.classList.add('agent-msg');
        } else if (log.includes('[SİSTEM]')) {
            p.classList.add('system-msg');
        } else if (log.includes('[BAŞARILI]')) {
            p.classList.add('success-msg');
        } else if (log.includes('[HATA]')) {
            p.classList.add('error-msg');
        }
        
        p.textContent = log;
        terminalLog.appendChild(p);
    }
    
    lastLogCount = logs.length;
    terminalLog.scrollTop = terminalLog.scrollHeight; // Auto scroll
}

function updateMails(mails) {
    if (!mails) return;
    if (mails.length === lastMailCount) return;
    
    if (mails.length === 0) {
        mailsContainer.innerHTML = `<div class="no-data">Gönderilen e-posta bulunmuyor.</div>`;
        lastMailCount = 0;
        return;
    }
    
    let html = '';
    mails.slice().reverse().forEach(mail => {
        let isMockStr = mail.status === 'mock' ? ' (MOCK MODU)' : '';
        let recipientDisplay = mail.to_name ? `${mail.to_name} (${mail.to})` : mail.to;
        html += `
        <div class="mail-item">
            <div class="mail-header-info">
                <span>Kime: <strong>${recipientDisplay}</strong></span>
                <span>Durum: <strong>${mail.status.toUpperCase()}${isMockStr}</strong></span>
            </div>
            <div class="mail-subject">${mail.subject}</div>
            <div class="mail-body">${mail.body.replace(/<[^>]*>/g, '')}</div>
        </div>
        `;
    });
    
    mailsContainer.innerHTML = html;
    lastMailCount = mails.length;
}

function updateReplySelectors(members) {
    if (!members) return;
    
    // Eğer select options boşsa veya değiştiyse doldur
    const currentOptionsCount = replySenderSelect.options.length;
    if (currentOptionsCount !== members.length) {
        let html = '';
        members.forEach(m => {
            html += `<option value="${m.name}">${m.name} (${m.role})</option>`;
        });
        replySenderSelect.innerHTML = html;
    }
}

// Toast helper
function showToast(message) {
    toastEl.textContent = message;
    toastEl.style.display = 'block';
    
    setTimeout(() => {
        toastEl.style.display = 'none';
    }, 4000);
}

function updateWhatsapps(whatsapps) {
    if (!whatsapps) return;
    if (whatsapps.length === lastWhatsAppCount) return;
    
    if (whatsapps.length === 0) {
        whatsappsContainer.innerHTML = `<div class="no-data">Gönderilen WhatsApp mesajı bulunmuyor.</div>`;
        lastWhatsAppCount = 0;
        sentWhatsappsCount.textContent = '0';
        return;
    }
    
    let html = '';
    whatsapps.slice().reverse().forEach(wa => {
        let isMockStr = wa.status === 'mock' ? ' (MOCK MODU)' : '';
        let recipientDisplay = wa.to_name ? `${wa.to_name} (${wa.to})` : wa.to;
        html += `
        <div class="mail-item">
            <div class="mail-header-info">
                <span>Kime: <strong>${recipientDisplay}</strong></span>
                <span>Durum: <strong>${wa.status.toUpperCase()}${isMockStr}</strong></span>
            </div>
            <div class="mail-body" style="white-space: pre-wrap; font-family: inherit;">${wa.body}</div>
        </div>
        `;
    });
    
    whatsappsContainer.innerHTML = html;
    lastWhatsAppCount = whatsapps.length;
    sentWhatsappsCount.textContent = whatsapps.length;
}

function syncSettings(state) {
    const commChannelSelect = document.getElementById('comm-channel');
    if (commChannelSelect && document.activeElement !== commChannelSelect && state.comm_channel) {
        commChannelSelect.value = state.comm_channel;
    }
    const twilioSidInput = document.getElementById('twilio-sid');
    if (twilioSidInput && document.activeElement !== twilioSidInput && state.twilio_sid) {
        twilioSidInput.value = state.twilio_sid;
    }
    const twilioNumberInput = document.getElementById('twilio-number');
    if (twilioNumberInput && document.activeElement !== twilioNumberInput && state.twilio_number) {
        twilioNumberInput.value = state.twilio_number;
    }
}
