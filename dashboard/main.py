import os
import time
import asyncio
import pandas as pd
from typing import Optional
from pydantic import BaseModel
import uvicorn
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI(title="Oasis.AI Telemetry Dashboard")

# Global Telemetry State
latest_telemetry = {
    "timestamp": time.time(),
    "object_detected": "",
    "confidence": 0.0,
    "inference_time": 0.0
}

class TelemetryPayload(BaseModel):
    object_detected: str
    confidence: float
    inference_time: float

def get_metrics():
    """Scans the offroad_segmentation directory for the latest training run."""
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    runs_dir = os.path.join(base_dir, "offroad_segmentation")
    
    if not os.path.exists(runs_dir):
        return None
        
    subdirs = [os.path.join(runs_dir, d) for d in os.listdir(runs_dir) if os.path.isdir(os.path.join(runs_dir, d))]
    if not subdirs:
        return None
        
    latest_run = max(subdirs, key=os.path.getmtime)
    run_name = os.path.basename(latest_run)
    
    csv_path = os.path.join(latest_run, "results.csv")
    weights_dir = os.path.join(latest_run, "weights")
    
    iou = 0.0
    precision = 0.0
    
    if os.path.exists(csv_path):
        try:
            df = pd.read_csv(csv_path)
            df.columns = df.columns.str.strip() # Clean YOLO spaces
            # Extract last row metrics
            # YOLO columns can vary: metrics/mAP50-95(B) or (M)
            last_row = df.iloc[-1]
            try:
                # Segmentation map priority
                iou = last_row.get("metrics/mAP50-95(M)", last_row.get("metrics/mAP50-95(B)", 0.0))
                precision = last_row.get("metrics/precision(M)", last_row.get("metrics/precision(B)", 0.0))
            except Exception:
                pass
        except Exception:
             pass
             
    weights_files = []
    if os.path.exists(weights_dir):
        weights_files = [f for f in os.listdir(weights_dir) if f.endswith(".pt")]
        
    return {
        "run_name": run_name,
        "iou": float(iou),
        "precision": float(precision),
        "weights": weights_files
    }

@app.post("/api/telemetry")
async def update_telemetry(payload: TelemetryPayload):
    """Bridge scripts hit this endpoint to push live detections."""
    global latest_telemetry
    latest_telemetry = {
        "timestamp": time.time(),
        "object_detected": payload.object_detected,
        "confidence": payload.confidence,
        "inference_time": payload.inference_time
    }
    return {"status": "success"}

@app.get("/api/poll")
async def poll_data(last_seen: float = 0):
    """Long polling implementation for instantaneous UI updates."""
    start_time = time.time()
    # Hold the connection open for up to 30 seconds wait loop
    while time.time() - start_time < 30:
        if latest_telemetry["timestamp"] > last_seen:
            return latest_telemetry
        await asyncio.sleep(0.2)
    return {"status": "timeout", "timestamp": last_seen}

@app.get("/", response_class=HTMLResponse)
async def read_dashboard():
    """Serves the Oasis.AI Telemetry Dashboard HTML page dynamically."""
    
    metrics = get_metrics()
    
    if not metrics:
        return """
        <html>
        <head>
            <style>
                body { background: #0b0f19; color: white; display: flex; justify-content: center; align-items: center; height: 100vh; font-family: sans-serif; }
                .loader { border: 4px solid #1e293b; border-top: 4px solid #0ea5e9; border-radius: 50%; width: 40px; height: 40px; animation: spin 1s linear infinite; margin-bottom: 20px;}
                @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
                .container {text-align: center;}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="loader"></div>
                <h2>System Initializing...</h2>
                <p>Waiting for offroad_segmentation metrics to generate.</p>
                <script>setInterval(() => window.location.reload(), 5000);</script>
            </div>
        </body>
        </html>
        """
        
    # Render Dynamic HTML
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Oasis.AI - UGV Telemetry Dashboard</title>
        <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&family=JetBrains+Mono:wght@400;700&display=swap" rel="stylesheet">
        <style>
            :root {{
                --bg-color: #0b0f19;
                --surface-color: rgba(22, 28, 45, 0.6);
                --surface-border: rgba(255, 255, 255, 0.08);
                --text-primary: #f8fafc;
                --text-secondary: #94a3b8;
                --accent-glow: #0ea5e9;
                --accent-secondary: #8b5cf6;
                --danger-color: #ef4444;
                --success-color: #10b981;
                --warning-color: #f59e0b;
                --estop-glow: rgba(239, 68, 68, 0.4);
            }}

            body {{
                margin: 0; padding: 0; font-family: 'Outfit', sans-serif;
                background-color: var(--bg-color); color: var(--text-primary);
                min-height: 100vh; display: flex; flex-direction: column;
            }}

            header {{
                padding: 1.5rem 5%; display: flex; justify-content: space-between; align-items: center;
                border-bottom: 1px solid var(--surface-border); background: rgba(11, 15, 25, 0.8);
                backdrop-filter: blur(12px); z-index: 10;
            }}

            .logo {{ font-size: 1.8rem; font-weight: 700; letter-spacing: 1px; display: flex; align-items: center; gap: 10px; }}
            .logo span {{ background: linear-gradient(135deg, var(--accent-glow), var(--accent-secondary)); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }}

            .status-badge {{
                display: flex; align-items: center; gap: 8px; font-size: 0.9rem; font-weight: 600;
                padding: 8px 16px; border-radius: 50px; background: rgba(16, 185, 129, 0.1); color: var(--success-color);
                border: 1px solid rgba(16, 185, 129, 0.2); transition: all 0.3s ease;
            }}
            .status-badge.estop {{
                background: rgba(239, 68, 68, 0.1); color: var(--danger-color); border-color: var(--danger-color);
                animation: estop-pulse 1s infinite alternate;
            }}
            @keyframes estop-pulse {{ from {{ box-shadow: 0 0 10px var(--estop-glow); }} to {{ box-shadow: 0 0 30px var(--danger-color); }} }}

            .dashboard-grid {{ display: grid; grid-template-columns: 1fr 300px; gap: 2rem; padding: 2rem 5%; flex-grow: 1; }}

            .panel {{ background: var(--surface-color); border: 1px solid var(--surface-border); border-radius: 16px; padding: 1.5rem; backdrop-filter: blur(16px); box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3); transition: transform 0.3s ease; position: relative; overflow: hidden; }}
            .panel-title {{ font-size: 1.1rem; font-weight: 600; color: var(--text-secondary); margin-bottom: 1.5rem; text-transform: uppercase; letter-spacing: 1px; display: flex; align-items: center; gap: 10px; justify-content: space-between;}}

            .btn-override {{
                background: rgba(255, 255, 255, 0.05); color: var(--text-primary); border: 1px solid var(--surface-border);
                padding: 6px 12px; border-radius: 6px; font-family: 'Outfit'; font-size: 0.8rem; cursor: pointer; transition: all 0.2s;
            }}
            .btn-override:hover {{ background: rgba(239, 68, 68, 0.2); border-color: var(--danger-color); color: var(--danger-color); }}

            .widgets-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1.5rem; }}
            .widget-card {{ background: rgba(15, 23, 42, 0.6); border: 1px solid rgba(255,255,255,0.05); border-radius: 12px; padding: 1.5rem; text-align: center; position: relative; }}
            .widget-value {{ font-family: 'JetBrains Mono', monospace; font-size: 2.5rem; font-weight: 700; margin: 10px 0; color: var(--text-primary); text-shadow: 0 0 20px rgba(14, 165, 233, 0.4); }}
            .widget-label {{ font-size: 0.9rem; color: var(--text-secondary); text-transform: uppercase; letter-spacing: 1px; }}

            .alerts-panel {{ min-height: 150px; display: flex; flex-direction: column; justify-content: center; }}
            .alert-box {{ background: rgba(15, 23, 42, 0.6); border: 1px solid rgba(255, 255, 255, 0.05); border-radius: 12px; padding: 1.2rem; display: flex; align-items: center; gap: 15px; transition: all 0.2s ease; opacity: 0.7; }}
            
            .alert-box.active {{
                background: rgba(239, 68, 68, 0.1); border-color: var(--danger-color); opacity: 1;
                animation: flash-red 1s infinite;
            }}
            @keyframes flash-red {{ 0%, 100% {{ box-shadow: 0 0 10px rgba(239, 68, 68, 0.2); }} 50% {{ box-shadow: 0 0 30px rgba(239, 68, 68, 0.6); }} }}

            .alert-icon {{ background: #334155; color: white; width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: bold; font-size: 1.2rem; transition: background 0.3s;}}
            .alert-box.active .alert-icon {{ background: var(--danger-color); box-shadow: 0 0 15px rgba(239, 68, 68, 0.5); }}
            .alert-text h3 {{ margin: 0 0 5px 0; font-size: 1.1rem; color: var(--text-primary); transition: color 0.3s; }}
            .alert-box.active .alert-text h3 {{ color: var(--danger-color); }}
            .alert-text p {{ margin: 0; color: var(--text-secondary); font-size: 0.9rem; }}

            .leaderboard-list {{ list-style: none; padding: 0; margin: 0; display: flex; flex-direction: column; gap: 10px; }}
            .leaderboard-item {{ display: flex; justify-content: space-between; align-items: center; padding: 10px; background: rgba(255, 255, 255, 0.03); border-radius: 8px; border-left: 3px solid #cbd5e1; }}
            .leaderboard-item.rank-1 {{ border-left-color: var(--warning-color); background: linear-gradient(90deg, rgba(245, 158, 11, 0.1), transparent); }}
            .run-name {{ font-weight: 600; font-size: 0.95rem; }}
        </style>
    </head>
    <body>

        <header>
            <div class="logo">Oasis.<span>AI</span></div>
            <div id="system-status" class="status-badge">SYSTEM ONLINE</div>
        </header>

        <div class="dashboard-grid">
            <div class="telemetry-area">
                <div class="panel">
                    <div class="panel-title">
                        <span>Live Telemetry</span>
                        <button class="btn-override" onclick="alert('Manual Override Engaged: Relinquishing autonomous control.')">MANUAL OVERRIDE</button>
                    </div>
                    <div class="widgets-grid">
                        <div class="widget-card">
                            <div class="widget-label">Mean Precision</div>
                            <div class="widget-value">{metrics['precision']:.3f}</div>
                        </div>
                        <div class="widget-card">
                            <div class="widget-label">mAP50-95 (IoU)</div>
                            <div class="widget-value">{metrics['iou']:.3f}</div>
                        </div>
                        <div class="widget-card">
                            <div class="widget-label">Live Inference Time</div>
                            <div class="widget-value" id="speed-display">-<span style="font-size:1.2rem;color:#94a3b8">ms</span></div>
                        </div>
                    </div>
                </div>

                <div class="panel alerts-panel">
                    <div class="panel-title">Active Detection Alerts</div>
                    <div class="alert-box" id="collision-alert">
                        <div class="alert-icon">!</div>
                        <div class="alert-text">
                            <h3 id="alert-title">Area Clear</h3>
                            <p id="alert-desc">Scanning surroundings via connected bridge node...</p>
                        </div>
                    </div>
                </div>
            </div>

            <div class="panel">
                <div class="panel-title">Model Weights ({metrics['run_name']})</div>
                <ul class="leaderboard-list">
                    {"".join([f'<li class="leaderboard-item {"rank-1" if "best" in w else ""}"><div><div class="run-name">{w}</div></div></li>' for w in metrics['weights']]) or '<li class="leaderboard-item"><div class="run-name">No weights found...</div></li>'}
                </ul>
            </div>
        </div>

        <!-- Long Polling Client -->
        <script>
            let lastSeenIndex = 0;
            let timeoutId;

            async function pollTelemetry() {{
                try {{
                    const res = await fetch(`/api/poll?last_seen=${{lastSeenIndex}}`, {{
                        // Prevent browser caching the polling response
                        headers: {{'Cache-Control': 'no-cache'}}
                    }});
                    
                    if (res.ok) {{
                        const data = await res.json();
                        if (data.status !== 'timeout') {{
                            lastSeenIndex = data.timestamp;
                            updateUI(data);
                        }}
                    }}
                }} catch (e) {{
                    console.error("Polling error:", e);
                }} finally {{
                    // Wait a minimal gap before reconnecting to save network thrash
                    setTimeout(pollTelemetry, 500); 
                }}
            }}

            function updateUI(data) {{
                // Handle Inference Speed & Emergency Stop logic
                const speedDisplay = document.getElementById('speed-display');
                const sysStatus = document.getElementById('system-status');
                
                if (data.inference_time > 0) {{
                    speedDisplay.innerHTML = `${{data.inference_time.toFixed(1)}}<span style="font-size:1.2rem;color:#94a3b8">ms</span>`;
                }}
                
                if (data.inference_time > 50.0) {{
                    sysStatus.innerHTML = 'EMERGENCY STOP (SPEED THRESHOLD EXCEEDED)';
                    sysStatus.classList.add('estop');
                    speedDisplay.style.color = 'var(--danger-color)';
                }} else {{
                    sysStatus.innerHTML = 'SYSTEM ONLINE';
                    sysStatus.classList.remove('estop');
                    speedDisplay.style.color = 'var(--text-primary)';
                }}

                // Handle Obstacle Detection
                const alertBox = document.getElementById('collision-alert');
                const alertTitle = document.getElementById('alert-title');
                const alertDesc = document.getElementById('alert-desc');

                if (data.object_detected) {{
                    alertBox.classList.add('active');
                    alertTitle.innerHTML = `Critical Obstacle Detected`;
                    alertDesc.innerHTML = `Class '<strong>${{data.object_detected}}</strong>' detected (Confidence: ${(data.confidence * 100).toFixed(1)}%). Initiating avoidance...`;
                    
                    // Clear the alert after 4 seconds of silence
                    clearTimeout(timeoutId);
                    timeoutId = setTimeout(() => {{
                        alertBox.classList.remove('active');
                        alertTitle.innerHTML = 'Area Clear';
                        alertDesc.innerHTML = 'Scanning surroundings via connected bridge node...';
                        speedDisplay.innerHTML = `-<span style="font-size:1.2rem;color:#94a3b8">ms</span>`;
                    }}, 4000);
                }}
            }}

            // Start Polling Loop
            pollTelemetry();
        </script>
    </body>
    </html>
    """
    return html_content

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
