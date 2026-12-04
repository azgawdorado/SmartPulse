"""
Widgets interactifs exclusifs SmartPulse
1. Cercle de santé 360° pour la tension artérielle (battement animé doux, typographie claire)
2. Véritable chronomètre interactif en temps réel (JavaScript) avec compte à rebours actif
"""

import streamlit.components.v1 as components
import os
import base64

def get_base64_image(image_path: str) -> str:
    if os.path.exists(image_path):
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return ""

def render_circle_widget(systolic: float, diastolic: float, pulse: int = 70, guideline: str = "ESH", logo_path: str = "assets/bp_logo.png", height: int = 360):
    """Affiche le grand cercle central de statut de santé avec animation douce et sans décimales."""
    sys_int = int(round(systolic))
    dia_int = int(round(diastolic))
    map_val = round((2 * dia_int + sys_int) / 3.0, 1)
    pp_val = sys_int - dia_int

    # Classification médicale en français
    if sys_int >= 180 or dia_int >= 120:
        label = "CRISE / URGENCE"
        color = "#D32F2F"
        bg = "#FFEBEE"
        ring = "#EF5350"
    elif sys_int < 120 and dia_int < 80:
        label = "TENSION OPTIMALE"
        color = "#2E7D32"
        bg = "#E8F5E9"
        ring = "#66BB6A"
    elif sys_int < 130 and dia_int < 85:
        label = "TENSION NORMALE"
        color = "#388E3C"
        bg = "#E8F5E9"
        ring = "#81C784"
    elif sys_int < 135 and dia_int < 85:
        label = "NORMALE HAUTE"
        color = "#E65100"
        bg = "#FFF3E0"
        ring = "#FFA726"
    elif sys_int < 160 or dia_int < 100:
        label = "HTA GRADE 1"
        color = "#D84315"
        bg = "#FBE9E7"
        ring = "#FF7043"
    else:
        label = "HTA GRADE 2+"
        color = "#C2185B"
        bg = "#FCE4EC"
        ring = "#EC407A"

    logo_b64 = get_base64_image(logo_path)
    logo_tag = f'<img src="data:image/png;base64,{logo_b64}" style="width: 40px; height: 40px; border-radius: 50%; object-fit: cover; margin-bottom: 4px; box-shadow: 0 4px 10px rgba(216,67,21,0.25);">' if logo_b64 else '🫀'

    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@600;700;800;900&family=Plus+Jakarta+Sans:wght@500;600;700&display=swap" rel="stylesheet">
    <style>
    * {{
        box-sizing: border-box;
    }}
    html, body {{
        margin: 0;
        padding: 0;
        width: 100%;
        height: 100%;
        min-height: 100%;
        background: transparent;
        display: flex;
        justify-content: center;
        align-items: center;
        overflow: hidden;
        font-family: 'Plus Jakarta Sans', sans-serif;
    }}
    .widget-wrapper {{
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        width: 100%;
        padding: 6px 10px;
    }}
    .circle-card {{
        width: 245px;
        height: 245px;
        border-radius: 50%;
        background: radial-gradient(circle at 35% 30%, #FFFFFF 0%, #FFF8F4 65%, #FFEFE8 100%);
        border: 6px solid #FFFFFF;
        box-shadow: 
            0 14px 34px rgba(216, 67, 21, 0.16),
            0 0 0 4px rgba(255, 107, 74, 0.18),
            0 0 0 10px rgba(255, 138, 101, 0.10);
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        text-align: center;
        position: relative;
        animation: pulseHeart 4s ease-in-out infinite alternate;
        margin: auto;
        flex-shrink: 0;
    }}
    @keyframes pulseHeart {{
        0% {{ transform: scale(1); box-shadow: 0 12px 28px rgba(216, 67, 21, 0.15), 0 0 0 4px rgba(255, 107, 74, 0.15); }}
        100% {{ transform: scale(1.02); box-shadow: 0 18px 38px rgba(216, 67, 21, 0.24), 0 0 0 7px rgba(255, 107, 74, 0.22); }}
    }}
    .val-text {{
        font-family: 'Outfit', sans-serif;
        font-size: 46px;
        font-weight: 900;
        color: #2B2D42;
        line-height: 1.05;
        margin: 4px 0 2px 0;
    }}
    .val-slash {{
        color: #FF8A65;
        font-weight: 700;
        margin: 0 3px;
    }}
    .unit-text {{
        font-size: 11px;
        font-weight: 700;
        color: #8D99AE;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        margin-top: 2px;
    }}
    .badge-pill {{
        background: {bg};
        color: {color};
        font-size: 12px;
        font-weight: 800;
        letter-spacing: 0.6px;
        padding: 5px 16px;
        border-radius: 20px;
        margin-top: 10px;
        border: 1.5px solid {ring};
    }}
    .metrics-strip {{
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 14px;
        margin-top: 28px;
        flex-wrap: wrap;
    }}
    .metric-capsule {{
        background: #FFFFFF;
        border: 1.5px solid #FFD3C2;
        border-radius: 16px;
        padding: 6px 16px;
        font-size: 13px;
        font-weight: 600;
        color: #606470;
        box-shadow: 0 2px 8px rgba(216, 67, 21, 0.05);
        display: flex;
        align-items: center;
        gap: 6px;
    }}
    .metric-capsule b {{
        color: #2B2D42;
        font-weight: 800;
    }}
    </style>
    </head>
    <body>
        <div class="widget-wrapper">
            <div class="circle-card">
                {logo_tag}
                <div class="val-text">{sys_int}<span class="val-slash">/</span>{dia_int}</div>
                <div class="unit-text">mmHg • Moyenne Validée (7j)</div>
                <div class="badge-pill">{label}</div>
            </div>
            <div class="metrics-strip">
                <div class="metric-capsule">💓 Pouls : <b>{pulse}</b> bpm</div>
                <div class="metric-capsule">🩺 PAM : <b>{map_val}</b> mmHg</div>
                <div class="metric-capsule">⚡ P. Pulsée : <b>{pp_val}</b> mmHg</div>
            </div>
        </div>
    </body>
    </html>
    """
    components.html(html_code, height=height)

def render_live_timer_widget(height: int = 245):
    """Chronomètre interactif en temps réel (JavaScript) avec décompte actif à la seconde."""
    html_code = """
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@700;800;900&family=Plus+Jakarta+Sans:wght@600;700&display=swap" rel="stylesheet">
    <style>
    * {
        box-sizing: border-box;
    }
    body {
        margin: 0;
        padding: 4px;
        font-family: 'Plus Jakarta Sans', sans-serif;
        background: transparent;
        overflow: hidden;
    }
    .timer-container {
        background: linear-gradient(135deg, #FFF6F2 0%, #FFEFEA 100%);
        border: 2px dashed #FFAB91;
        border-radius: 18px;
        padding: 14px 16px 16px 16px;
        text-align: center;
        box-sizing: border-box;
    }
    .tab-bar {
        display: flex;
        justify-content: center;
        gap: 8px;
        margin-bottom: 8px;
    }
    .tab-btn {
        background: #FFFFFF;
        border: 1.5px solid #FFD3C2;
        border-radius: 12px;
        padding: 5px 14px;
        font-size: 12.5px;
        font-weight: 700;
        color: #606470;
        cursor: pointer;
        transition: all 0.2s;
    }
    .tab-btn.active {
        background: #D84315;
        border-color: #BF360C;
        color: #FFFFFF;
        box-shadow: 0 4px 10px rgba(216, 67, 21, 0.3);
    }
    .clock-display {
        font-family: 'Outfit', monospace;
        font-size: 46px;
        font-weight: 900;
        color: #D84315;
        letter-spacing: 2px;
        margin: 2px 0;
        line-height: 1.1;
    }
    .progress-bar-bg {
        width: 85%;
        height: 6px;
        background: #FFE0D3;
        border-radius: 4px;
        margin: 8px auto 10px auto;
        overflow: hidden;
    }
    .progress-bar-fill {
        height: 100%;
        width: 100%;
        background: linear-gradient(90deg, #FF8A65, #D84315);
        transition: width 1s linear;
    }
    .breath-box {
        font-size: 13px;
        font-weight: 700;
        color: #D84315;
        margin-bottom: 10px;
        min-height: 20px;
        transition: color 0.3s;
    }
    .btn-row {
        display: flex;
        justify-content: center;
        gap: 12px;
        padding-bottom: 2px;
    }
    .ctrl-btn {
        padding: 8px 22px;
        border-radius: 12px;
        font-size: 14px;
        font-weight: 700;
        cursor: pointer;
        border: none;
        transition: all 0.2s;
    }
    .btn-primary {
        background: linear-gradient(135deg, #FF6B4A 0%, #D84315 100%);
        color: white;
        box-shadow: 0 4px 12px rgba(216, 67, 21, 0.3);
    }
    .btn-primary:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 16px rgba(216, 67, 21, 0.4);
    }
    .btn-secondary {
        background: #FFFFFF;
        color: #555555;
        border: 1.5px solid #FFD3C2;
    }
    .btn-secondary:hover {
        background: #FFF5F1;
    }
    </style>
    </head>
    <body>
        <div class="timer-container">
            <div class="tab-bar">
                <button class="tab-btn active" id="btnMode5" onclick="setMode(300, this)">🧘 Repos de 5 Min</button>
                <button class="tab-btn" id="btnMode1" onclick="setMode(60, this)">⏳ Intervalle d'1 Min</button>
            </div>
            
            <div class="clock-display" id="clock">05:00</div>
            
            <div class="progress-bar-bg">
                <div class="progress-bar-fill" id="pBar"></div>
            </div>

            <div class="breath-box" id="breathText">🌿 Inspirez doucement (4s) • Bloquez (4s) • Expirez (6s)</div>

            <div class="btn-row">
                <button class="ctrl-btn btn-primary" id="btnStart" onclick="toggleTimer()">▶️ Démarrer</button>
                <button class="ctrl-btn btn-secondary" onclick="resetTimer()">🔄 Réinitialiser</button>
            </div>
        </div>

        <script>
        let totalSeconds = 300;
        let remainingSeconds = 300;
        let timerInterval = null;
        let isRunning = false;

        const breathCycle = [
            "🌬️ Inspirez calmement par le nez (4s)...",
            "🧘 Retenez votre respiration (4s)...",
            "💨 Expirez lentement par la bouche (6s)...",
            "🌿 Relâchez vos épaules et votre dos..."
        ];
        let breathIdx = 0;

        function updateClockDisplay() {
            const m = Math.floor(remainingSeconds / 60).toString().padStart(2, '0');
            const s = (remainingSeconds % 60).toString().padStart(2, '0');
            document.getElementById('clock').innerText = `${m}:${s}`;
            
            const pct = (remainingSeconds / totalSeconds) * 100;
            document.getElementById('pBar').style.width = pct + '%';
        }

        function toggleTimer() {
            const btn = document.getElementById('btnStart');
            if (isRunning) {
                // Pause
                clearInterval(timerInterval);
                timerInterval = null;
                isRunning = false;
                btn.innerText = "▶️ Reprendre";
                btn.className = "ctrl-btn btn-primary";
            } else {
                // Start
                isRunning = true;
                btn.innerText = "⏸️ Pause";
                btn.className = "ctrl-btn btn-secondary";
                
                timerInterval = setInterval(() => {
                    if (remainingSeconds > 0) {
                        remainingSeconds--;
                        updateClockDisplay();
                        
                        if (remainingSeconds % 4 === 0) {
                            breathIdx = (breathIdx + 1) % breathCycle.length;
                            document.getElementById('breathText').innerText = breathCycle[breathIdx];
                        }
                    } else {
                        clearInterval(timerInterval);
                        timerInterval = null;
                        isRunning = false;
                        btn.innerText = "▶️ Démarrer";
                        btn.className = "ctrl-btn btn-primary";
                        document.getElementById('clock').innerText = "00:00";
                        document.getElementById('breathText').innerText = "✅ Temps de repos terminé ! Vous pouvez lancer la mesure.";
                        document.getElementById('breathText').style.color = "#2E7D32";
                    }
                }, 1000);
            }
        }

        function resetTimer() {
            if (timerInterval) {
                clearInterval(timerInterval);
                timerInterval = null;
            }
            isRunning = false;
            remainingSeconds = totalSeconds;
            document.getElementById('btnStart').innerText = "▶️ Démarrer";
            document.getElementById('btnStart').className = "ctrl-btn btn-primary";
            document.getElementById('breathText').innerText = totalSeconds === 300 
                ? "🌿 Inspirez doucement (4s) • Bloquez (4s) • Expirez (6s)" 
                : "🫀 Gardez le brassard en place à hauteur du cœur";
            document.getElementById('breathText').style.color = "#D84315";
            updateClockDisplay();
        }

        function setMode(seconds, tabEl) {
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            tabEl.classList.add('active');
            totalSeconds = seconds;
            resetTimer();
        }

        updateClockDisplay();
        </script>
    </body>
    </html>
    """
    components.html(html_code, height=height)
