package com.smilespreader05.jarvis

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

    private fun chemicalHtml(reactants: String): String = """
        <!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>
        ${baseCss()}
        </style></head><body>
        <h2>🧪 Chemical Mixer Simulator</h2>
        <div class="row">
          <input id="a" value="${reactants.replace("\"","")}" style="flex:1;padding:8px;border-radius:8px;border:1px solid #00E5FF;background:#111631;color:#fff">
          <button onclick="mix()">MIX</button>
        </div>
        <canvas id="c" width="520" height="280"></canvas>
        <div class="box" id="out">Reactants daal kar MIX dabao.</div>
        <script>
        const cv=document.getElementById('c'),x=cv.getContext('2d');let bubbles=[],color='#00E5FF',flash=0;
        function mix(){
          const q=document.getElementById('a').value.toLowerCase();
          bubbles=[];flash=60;
          if((q.includes('hcl')&&q.includes('naoh'))||(q.includes('acid')&&q.includes('base'))){
            color='#00E5FF';document.getElementById('out').innerHTML='<b>HCl + NaOH → NaCl + H2O</b><br>Neutralization reaction! Salt + Water banta hai, heat release hoti hai.';
          } else if(q.includes('zn')&&q.includes('hcl')){
            color='#FFD600';document.getElementById('out').innerHTML='<b>Zn + 2HCl → ZnCl2 + H2↑</b><br>Hydrogen gas bubbles nikalti hain (pop sound test).';
          } else if(q.includes('nahco3')&&q.includes('vinegar')||q.includes('baking')&&q.includes('acid')){
            color='#FF6F91';document.getElementById('out').innerHTML='<b>NaHCO3 + CH3COOH → CO2↑ + H2O + Salt</b><br>CO2 gas bubbles (fizz).';
          } else {
            color='#B388FF';document.getElementById('out').innerHTML='Mixture prepared for: <b>'+document.getElementById('a').value+'</b><br>Observe color change / precipitate / bubbling.';
          }
          for(let i=0;i<30;i++)bubbles.push({x:180+Math.random()*160,y:240,vy:1+Math.random()*3,r:2+Math.random()*4});
        }
        function draw(){
          x.clearRect(0,0,520,280);
          x.strokeStyle='#00E5FF';x.lineWidth=4;
          x.beginPath();x.moveTo(160,80);x.lineTo(170,245);x.lineTo(350,245);x.lineTo(360,80);x.stroke();
          x.fillStyle=color+'66';x.beginPath();x.moveTo(175,150);x.lineTo(345,150);x.lineTo(347,240);x.lineTo(173,240);x.fill();
          bubbles.forEach(b=>{b.y-=b.vy;if(b.y<150)b.y=240;x.fillStyle='#fff';x.beginPath();x.arc(b.x,b.y,b.r,0,6.28);x.fill();});
          if(flash>0){x.fillStyle='rgba(255,214,0,'+(flash/120)+')';x.fillRect(0,0,520,280);flash--;}
          requestAnimationFrame(draw);
        }
        draw();
        </script></body></html>
    """.trimIndent()

    fun heartHtml(): String = """
        <!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>${baseCss()}</style></head><body>
        <h2>❤️ Human Heart Pumping Simulator</h2>
        <canvas id="c" width="520" height="280"></canvas>
        <div class="box">Right Side: Deoxygenated blood -> Lungs | Left Side: Oxygenated blood -> Body</div>
        <script>
        const cv=document.getElementById('c'),x=cv.getContext('2d');let t=0;
        function draw(){
          t+=0.06;x.clearRect(0,0,520,280);
          const s=1+Math.sin(t)*0.08;
          x.save();x.translate(260,140);x.scale(s,s);
          x.fillStyle='#E91E63';x.beginPath();x.arc(-35,-15,48,0,6.28);x.arc(35,-15,48,0,6.28);x.fill();
          x.fillStyle='#FF4081';x.beginPath();x.moveTo(-82,-5);x.lineTo(0,95);x.lineTo(82,-5);x.fill();
          x.restore();
          x.fillStyle='#00E5FF';x.font='14px sans-serif';x.fillText('Beat: '+(Math.sin(t)>0?'PUMP (Systole)':'FILL (Diastole)'),170,260);
          requestAnimationFrame(draw);
        }draw();
        </script></body></html>
    """.trimIndent()

    fun gearHtml(): String = """
        <!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>${baseCss()}</style></head><body>
        <h2>⚙️ Gear & Mechanism Simulator</h2>
        <canvas id="c" width="520" height="260"></canvas>
        <div class="box">Driver gear (Cyan) rotates -> Driven gear (Yellow) opposite direction & ratio ke hisaab se ghumta hai.</div>
        <script>
        const cv=document.getElementById('c'),x=cv.getContext('2d');let a=0;
        function gear(cx,cy,r,teeth,ang,col){
          x.strokeStyle=col;x.lineWidth=5;x.beginPath();x.arc(cx,cy,r,0,6.28);x.stroke();
          for(let i=0;i<teeth;i++){const th=ang+i*2*Math.PI/teeth;
            x.beginPath();x.moveTo(cx+Math.cos(th)*r,cy+Math.sin(th)*r);
            x.lineTo(cx+Math.cos(th)*(r+10),cy+Math.sin(th)*(r+10));x.stroke();}
        }
        function draw(){
          a+=0.02;x.clearRect(0,0,520,260);
          gear(180,130,60,12,a,'#00E5FF');
          gear(295,130,42,8,-a*1.5,'#FFD600');
          requestAnimationFrame(draw);
        }draw();
        </script></body></html>
    """.trimIndent()

    fun generateCustomWithLlm(topic: String, details: String): SimResult {
        tryLocal(topic, details)?.let { return it }
        val key = vault.getGroqKey()
        if (key.isBlank()) {
            return SimResult(
                chemicalHtml(details.ifBlank { topic }),
                "Groq key missing; basic Chemical Simulator opened for $topic.",
                false
            )
        }
        val prompt = """
            Create ONE self-contained mobile-friendly HTML5 file (no external links, no markdown fences)
            that visually simulates: "$topic". Extra details: "$details".
            Requirements:
            - Dark theme background #0A0E27, cyan #00E5FF accents.
            - Use <canvas> or animated SVG with interactive slider/buttons.
            - Show labels, live values, and a bottom info box explaining the concept/result
              (if chemical mixing, show balanced reaction equation + product answer).
            - Keep code compact (<160 lines) so it loads fast on Android WebView.
            Output ONLY raw HTML starting with <!DOCTYPE html>.
        """.trimIndent()
        return try {
            val body = JSONObject()
                .put("model", "llama-3.3-70b-versatile")
                .put("temperature", 0.3)
                .put("max_tokens", 1800)
                .put("messages", JSONArray()
                    .put(JSONObject().put("role", "system").put("content", "You output only raw runnable HTML5 simulation code."))
                    .put(JSONObject().put("role", "user").put("content", prompt))
                )
            val req = Request.Builder()
                .url("https://api.groq.com/openai/v1/chat/completions")
                .header("Authorization", "Bearer $key")
                .post(body.toString().toRequestBody(jsonType)).build()
            client.newCall(req).execute().use { resp ->
                if (!resp.isSuccessful) {
                    return SimResult(chemicalHtml(details.ifBlank { topic }), "LLM sim failed HTTP ${resp.code}; fallback opened.", false)
                }
                val raw = JSONObject(resp.body?.string().orEmpty())
                    .getJSONArray("choices").getJSONObject(0)
                    .getJSONObject("message").getString("content")
                val clean = cleanHtml(raw)
                if (!clean.contains("<html", true) && !clean.contains("<canvas", true) && !clean.contains("<svg", true)) {
                    return SimResult(chemicalHtml(details.ifBlank { topic }), "LLM output not valid HTML; fallback opened.", false)
                }
                SimResult(clean, "Custom simulator generated for $topic and opened in Sandbox.", true)
            }
        } catch (e: Exception) {
            SimResult(chemicalHtml(details.ifBlank { topic }), "Sim error: ${e.message}", false)
        }
    }

    private fun cleanHtml(raw: String): String {
        var s = raw.trim()
        s = s.replace(Regex("""^```[a-zA-Z]*\\s*"""), "")
        s = s.replace(Regex("""\\s*```$"""), "")
        val idx = s.indexOf("<!DOCTYPE", ignoreCase = true)
        if (idx > 0) s = s.substring(idx)
        val idx2 = s.indexOf("<html", ignoreCase = true)
        if (idx == -1 && idx2 > 0) s = s.substring(idx2)
        return s.trim()
    }
}
