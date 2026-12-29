content = r'''package com.smilespreader05.jarvis

import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONArray
import org.json.JSONObject
import java.util.concurrent.TimeUnit

class SimulationEngine(private val vault: VaultManager) {
    private val client = OkHttpClient.Builder()
        .connectTimeout(15, TimeUnit.SECONDS)
        .readTimeout(60, TimeUnit.SECONDS).build()
    private val jsonType = "application/json; charset=utf-8".toMediaType()

    data class SimResult(val html: String, val summary: String, val usedLlm: Boolean)

    fun tryLocal(topic: String, details: String): SimResult? {
        val t = (topic + " " + details).lowercase()
        return when {
            t.contains("lung") || t.contains("fefda") || t.contains("respir") || t.contains("breathing") ->
                SimResult(lungHtml(), "Human Lung & Respiratory Simulator opened. Slider se breathing control karo.", false)
            t.contains("engine") || t.contains("car") || t.contains("piston") || t.contains("ic engine") ->
                SimResult(engineHtml(), "4-Stroke Car Engine Simulator opened. RPM slider se speed badlo.", false)
            t.contains("chemical") || t.contains("mix") || t.contains("reaction") || t.contains("beaker") || t.contains("acid") || t.contains("base") ->
                SimResult(chemicalHtml(details.ifBlank { "HCl + NaOH" }), "Chemical Mixer opened. Reactants mix karke reaction dekho.", false)
            t.contains("heart") || t.contains("dil") || t.contains("blood") ->
                SimResult(heartHtml(), "Human Heart pumping simulator opened.", false)
            t.contains("gear") || t.contains("pulley") || t.contains("mechanism") || t.contains("lever") ->
                SimResult(gearHtml(), "Gear & Pulley mechanism simulator opened.", false)
            else -> null
        }
    }

    private fun baseCss(): String = """
        *{box-sizing:border-box} body{margin:0;background:#0A0E27;color:#E0F7FA;font-family:system-ui,sans-serif;padding:14px}
        h2{color:#00E5FF;margin:0 0 8px;font-size:18px}
        canvas{width:100%;max-width:520px;height:300px;background:#111631;border:1px solid #00E5FF55;border-radius:12px;display:block;margin:8px auto}
        .row{display:flex;gap:8px;flex-wrap:wrap;justify-content:center;margin:10px 0}
        button{background:#00E5FF;color:#0A0E27;border:0;padding:9px 14px;border-radius:8px;font-weight:700}
        input[type=range]{width:70%} label{font-size:13px;color:#80DEEA}
        .box{background:#111631;border:1px solid #00E5FF33;border-radius:10px;padding:10px;font-size:13px;line-height:1.5;margin-top:8px}
    """.trimIndent()

    fun lungHtml(): String = """
        <!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>
        ${baseCss()}
        </style></head><body>
        <h2>🫁 Human Lung Simulator</h2>
        <canvas id="c" width="520" height="300"></canvas>
        <div class="row"><label>Breathing Speed</label><input id="sp" type="range" min="10" max="100" value="40"></div>
        <div class="row"><button onclick="toggle()">Pause / Play</button></div>
        <div class="box" id="info">Diaphragm moves down -> Chest expands -> Air (O2) enters Alveoli -> O2 blood me, CO2 bahar.</div>
        <script>
        const cv=document.getElementById('c'),x=cv.getContext('2d');let t=0,run=true;
        document.getElementById('sp').oninput=e=>{};
        function toggle(){run=!run;}
        function draw(){
          if(run)t+=Number(document.getElementById('sp').value)*0.00035;
          x.clearRect(0,0,520,300);
          const exp=(Math.sin(t)+1)/2;
          // Trachea
          x.strokeStyle='#80DEEA';x.lineWidth=14;x.beginPath();x.moveTo(260,20);x.lineTo(260,85);x.stroke();
          // Left & Right Lungs
          const rw=45+exp*28, rh=70+exp*32;
          x.fillStyle='#FF6F91AA';x.strokeStyle='#FF4081';x.lineWidth=3;
          x.beginPath();x.ellipse(180,160,rw,rh,0.2,0,Math.PI*2);x.fill();x.stroke();
          x.beginPath();x.ellipse(340,160,rw,rh,-0.2,0,Math.PI*2);x.fill();x.stroke();
          // Diaphragm
          const dy=235-exp*35;
          x.strokeStyle='#00E5FF';x.lineWidth=6;x.beginPath();x.moveTo(80,dy);x.quadraticCurveTo(260,dy+25,440,dy);x.stroke();
          // O2 / CO2 particles
          for(let i=0;i<14;i++){
            const px=140+((i*73+t*120)%240), py=110+((i*37)%90);
            x.fillStyle=i%2?'#00E5FF':'#FFD600';x.beginPath();x.arc(px,py,4,0,6.28);x.fill();
          }
          x.fillStyle='#E0F7FA';x.font='13px sans-serif';
          x.fillText('Diaphragm: '+(exp>0.5?'DOWN (Inhale)':'UP (Exhale)'),180,285);
          requestAnimationFrame(draw);
        }
        draw();
        </script></body></html>
    """.trimIndent()

    fun engineHtml(): String = """
        <!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>
        ${baseCss()}
        </style></head><body>
        <h2>⚙️ 4-Stroke Car Engine Simulator</h2>
        <canvas id="c" width="520" height="300"></canvas>
        <div class="row"><label>RPM</label><input id="rpm" type="range" min="10" max="100" value="45"></div>
        <div class="box" id="stroke">Stroke: Intake -> Compression -> Power -> Exhaust</div>
        <script>
        const cv=document.getElementById('c'),x=cv.getContext('2d');let ang=0;
        function draw(){
          ang+=Number(document.getElementById('rpm').value)*0.004;
          x.clearRect(0,0,520,300);
          const cy=150,cx=260,r=70;
          // Cylinder
          x.strokeStyle='#00E5FF';x.lineWidth=4;x.strokeRect(180,50,160,180);
          // Piston position
          const py=105+Math.sin(ang)*55;
          x.fillStyle='#80DEEA';x.fillRect(190,py,140,32);
          // Crankshaft
          x.strokeStyle='#FFD600';x.lineWidth=5;x.beginPath();x.arc(260,275,22,0,6.28);x.stroke();
          const px=260+Math.cos(ang)*22, py2=275+Math.sin(ang)*22;
          x.beginPath();x.moveTo(260,py+32);x.lineTo(px,py2);x.stroke();
          x.fillStyle='#00E5FF';x.beginPath();x.arc(px,py2,7,0,6.28);x.fill();
          // Valves
          const s=Math.floor((ang/Math.PI)%4);
          const names=['INTAKE (Air+Fuel in)','COMPRESSION','POWER (Spark!)','EXHAUST (Gas out)'];
          x.fillStyle=s==0?'#00E5FF':'#555';x.fillRect(198,38,14,14);
          x.fillStyle=s==3?'#FF1744':'#555';x.fillRect(308,38,14,14);
          if(s==2){x.fillStyle='#FFD600';x.beginPath();x.arc(260,py-8,14,0,6.28);x.fill();}
          document.getElementById('stroke').innerText='Stroke: '+names[s];
          requestAnimationFrame(draw);
        }
        draw();
        </script></body></html>
    """.trimIndent()
'''
open("app/src/main/java/com/smilespreader05/jarvis/SimulationEngine.kt", "w", encoding="utf-8").write(content)
print("wrote SimulationEngine.kt part 1")
