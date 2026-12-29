package com.smilespreader05.jarvis

import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONArray
import org.json.JSONObject
import java.util.concurrent.TimeUnit

class HologramEngine(private val vault: VaultManager) {

    data class Result(val html: String, val summary: String, val usedLlm: Boolean)

    private val client = OkHttpClient.Builder()
        .connectTimeout(15, TimeUnit.SECONDS)
        .readTimeout(60, TimeUnit.SECONDS).build()
    private val jsonType = "application/json; charset=utf-8".toMediaType()

    fun tryLocal(topic: String): Result? {
        val t = topic.lowercase()
        val bp = when {
            t.contains("lung") || t.contains("respir") || t.contains("fefda") || t.contains("breath") -> Blueprints.lung()
            t.contains("engine") || t.contains("piston") || t.contains("cylinder") ||
                    (t.contains("car") && !t.contains("camera")) -> Blueprints.engine()
            t.contains("heart") || t.contains("dil") || t.contains("blood") -> BlueprintsExtra.heart()
            t.contains("gear") || t.contains("pulley") || t.contains("mechanism") || t.contains("belt") -> BlueprintsExtra.gear()
            else -> return null
        }
        val title = JSONObject(bp).optString("title", "Hologram")
        return Result(buildHtml(title, bp), "HOLOGRAM: $title — tap any glowing part to zoom inside. Use EXPLODE to disassemble.", false)
    }

    private val head = """<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no"><style>*{box-sizing:border-box;margin:0;padding:0;-webkit-tap-highlight-color:transparent}html,body{height:100%;background:#04071a;overflow:hidden;font-family:system-ui,sans-serif;color:#aef6ff;touch-action:none;user-select:none}canvas{display:block;position:fixed;inset:0;width:100vw;height:100vh}#top{position:fixed;top:0;left:0;right:0;padding:10px 12px;display:flex;align-items:center;gap:8px;background:linear-gradient(180deg,#04071acc,#04071a00);z-index:5;pointer-events:none}#top .btn{pointer-events:auto}#crumb{flex:1;font-size:11px;color:#7ee8ff;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;text-shadow:0 0 6px #00e5ff88}.btn{background:#00e5ff22;border:1px solid #00e5ff88;color:#d4fbff;border-radius:8px;padding:6px 10px;font-size:11px;font-weight:700;text-shadow:0 0 6px #00e5ff88}.btn:active{background:#00e5ff44}#bottom{position:fixed;left:0;right:0;bottom:0;padding:12px 14px 16px;background:linear-gradient(0deg,#04071ae6,#04071a00);z-index:5}#panelName{font-size:15px;font-weight:800;color:#00e5ff;text-shadow:0 0 10px #00e5ff88}#panelDesc{font-size:12px;color:#c9f7ff;margin-top:4px;line-height:1.45}#ctl{display:flex;align-items:center;gap:8px;margin-top:10px}#ctl label{font-size:11px;color:#7ee8ff}#ex{flex:1;accent-color:#00e5ff}</style></head><body><canvas id="cv"></canvas><div id="top"><button class="btn" id="back">← BACK</button><div id="crumb">LOADING</div><button class="btn" id="reset">⟲</button></div><div id="bottom"><div id="panelName">Tap a glowing part</div><div id="panelDesc">Tap any glowing part to zoom inside. Drag to pan. Pinch to zoom. Use EXPLODE to disassemble.</div><div id="ctl"><label>EXPLODE</label><input type="range" id="ex" min="0" max="100" value="0"></div></div><script>"""

    private val js1 = """
var DATA=__BP__,TITLE="__TITLE__";
var cv=document.getElementById('cv'),ctx=cv.getContext('2d'),W=0,H=0,DPR=Math.min(2,window.devicePixelRatio||1);
function rs(){W=innerWidth;H=innerHeight;cv.width=W*DPR;cv.height=H*DPR;ctx.setTransform(DPR,0,0,DPR,0,0);}
addEventListener('resize',rs);rs();
var parts=DATA.root,path=[],zoom=1,px=0,py=0,explode=0,selected=null,anim=null,t0=performance.now();
function pc(p){return{x:p.x+p.w/2,y:p.y+p.h/2};}
function eo(p){var c=pc(p);return{dx:(c.x-0.5)*explode,dy:(c.y-0.5)*explode};}
function rr(x,y,w,h,r){ctx.beginPath();ctx.moveTo(x+r,y);ctx.lineTo(x+w-r,y);ctx.quadraticCurveTo(x+w,y,x+w,y+r);ctx.lineTo(x+w,y+h-r);ctx.quadraticCurveTo(x+w,y+h,x+w-r,y+h);ctx.lineTo(x+r,y+h);ctx.quadraticCurveTo(x,y+h,x,y+h-r);ctx.lineTo(x,y+r);ctx.quadraticCurveTo(x,y,x+r,y);ctx.closePath();}
function draw(){
var t=(performance.now()-t0)/1000;
ctx.fillStyle='#04071a';ctx.fillRect(0,0,W,H);
ctx.strokeStyle='#00e5ff10';ctx.lineWidth=1;
var gs=Math.max(24,Math.min(W,H)*0.055*zoom);
var gx=((px%gs)+gs)%gs,gy=((py%gs)+gs)%gs;
for(var x=gx;x<W;x+=gs){ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,H);ctx.stroke();}
for(var y=gy;y<H;y+=gs){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(W,y);ctx.stroke();}
var sc=((t*90)%1)*H;
var gr=ctx.createLinearGradient(0,sc-50,0,sc+50);
gr.addColorStop(0,'#00e5ff00');gr.addColorStop(0.5,'#00e5ff22');gr.addColorStop(1,'#00e5ff00');
ctx.fillStyle=gr;ctx.fillRect(0,sc-50,W,100);
if(anim){
var p=Math.min(1,(performance.now()-anim.t0)/anim.dur);
var e=p<0.5?2*p*p:1-Math.pow(-2*p+2,2)/2;
zoom=anim.z0+(anim.z1-anim.z0)*e;
px=anim.px0+(anim.px1-anim.px0)*e;
py=anim.py0+(anim.py1-anim.py0)*e;
if(p>=1){var ap=anim.part;anim=null;if(ap.children&&ap.children.length)enter(ap);}
}
for(var i=0;i<parts.length;i++){
var p=parts[i],c=pc(p),ex=eo(p);
var cxw=c.x+ex.dx,cyw=c.y+ex.dy;
var sx=(cxw-p.w/2)*W*zoom+px,sy=(cyw-p.h/2)*H*zoom+py;
var sw=p.w*W*zoom,sh=p.h*H*zoom;
var sel=selected&&selected.id===p.id;
ctx.save();ctx.shadowColor='#00e5ff';ctx.shadowBlur=sel?26:16;
ctx.fillStyle=sel?'#00e5ff55':'#00e5ff1a';
rr(sx,sy,sw,sh,Math.min(sw,sh)*0.15);ctx.fill();
ctx.strokeStyle=sel?'#ffffff':'#00e5ff';ctx.lineWidth=sel?2.4:1.6;ctx.stroke();
ctx.restore();
if(p.children&&p.children.length){
var pr=4+Math.sin(t*4)*1.5;
ctx.fillStyle='#00e5ff';ctx.shadowColor='#00e5ff';ctx.shadowBlur=8;
ctx.beginPath();ctx.arc(sx+sw-10,sy+10,pr,0,6.28);ctx.fill();ctx.shadowBlur=0;
}
if(sw>60&&sh>22){
ctx.font='700 '+Math.min(16,Math.max(10,sw/8))+'px system-ui';
ctx.textAlign='center';ctx.textBaseline='middle';
ctx.fillStyle='#d4fbff';ctx.shadowColor='#00e5ff';ctx.shadowBlur=6;
ctx.fillText(p.name,sx+sw/2,sy+sh/2);ctx.shadowBlur=0;
}
}
requestAnimationFrame(draw);
}
function hit(wx,wy){
for(var i=parts.length-1;i>=0;i--){
var p=parts[i],c=pc(p),ex=eo(p);
var cx=c.x+ex.dx,cy=c.y+ex.dy;
if(wx>=cx-p.w/2&&wx<=cx+p.w/2&&wy>=cy-p.h/2&&wy<=cy+p.h/2)return p;
}
return null;
}
function selectPart(p){
selected=p;
document.getElementById('panelName').textContent=p.name;
document.getElementById('panelDesc').textContent=p.desc||'—';
if(p.children&&p.children.length){
var c=pc(p);
var z1=Math.min(W/(p.w*W),H/(p.h*H))*0.85;
if(z1<1)z1=1;if(z1>7)z1=7;
anim={t0:performance.now(),dur:450,z0:zoom,z1:z1,px0:px,px1:W/2-c.x*W*z1,py0:py,py1:H/2-c.y*H*z1,part:p};
}
}
function enter(p){
path.push({id:p.id,name:p.name});parts=p.children;
zoom=1;px=0;py=0;explode=0;selected=null;
document.getElementById('ex').value=0;
document.getElementById('panelName').textContent='Inside '+p.name;
document.getElementById('panelDesc').textContent='Tap a sub-part, drag to pan, or use EXPLODE.';
crumb();
}
function crumb(){
var s=TITLE;for(var i=0;i<path.length;i++)s+=' › '+path[i].name;
document.getElementById('crumb').textContent=s;
}
function goBack(){
if(path.length===0){zoom=1;px=0;py=0;selected=null;return;}
path.pop();
if(path.length===0){parts=DATA.root;}
else{
var list=DATA.root;
for(var i=0;i<path.length;i++){
var f=null;for(var j=0;j<list.length;j++)if(list[j].id===path[i].id){f=list[j];break;}
if(!f){list=DATA.root;break;}list=f.children||[];
}
parts=list;
}
zoom=1;px=0;py=0;explode=0;selected=null;
document.getElementById('ex').value=0;
document.getElementById('panelName').textContent='Tap a part';
document.getElementById('panelDesc').textContent='Zoom in to enter sub-parts.';
crumb();
}
"""

    private val js2 = """
var pts={},dn=null;
cv.addEventListener('pointerdown',function(e){
pts[e.pointerId]={x:e.clientX,y:e.clientY};
if(e.isPrimary===false)return;
dn={x:e.clientX,y:e.clientY,px:px,py:py,moved:false};
});
cv.addEventListener('pointermove',function(e){
if(pts[e.pointerId])pts[e.pointerId]={x:e.clientX,y:e.clientY};
var ids=Object.keys(pts);
if(ids.length===2){
var a=pts[ids[0]],b=pts[ids[1]];
if(a&&b){var d=Math.hypot(a.x-b.x,a.y-b.y);
if(cv._ld){zoom=Math.max(0.4,Math.min(8,zoom*d/cv._ld));}
cv._ld=d;
}
}
if(!dn)return;
var dx=e.clientX-dn.x,dy=e.clientY-dn.y;
if(Math.abs(dx)+Math.abs(dy)>8)dn.moved=true;
if(dn.moved){px=dn.px+dx;py=dn.py+dy;}
});
cv.addEventListener('pointerup',function(e){
if(dn&&!dn.moved){
var wx=(e.clientX-px)/(W*zoom),wy=(e.clientY-py)/(H*zoom);
var h=hit(wx,wy);if(h)selectPart(h);
}
dn=null;delete pts[e.pointerId];cv._ld=0;
});
cv.addEventListener('pointercancel',function(e){dn=null;delete pts[e.pointerId];cv._ld=0;});
document.getElementById('back').onclick=goBack;
document.getElementById('reset').onclick=function(){zoom=1;px=0;py=0;explode=0;selected=null;document.getElementById('ex').value=0;};
document.getElementById('ex').oninput=function(e){explode=Number(e.target.value)/100;};
crumb();requestAnimationFrame(draw);
"""
    private val tailHtml = "</script></body></html>"

    private fun buildHtml(title: String, bp: String): String {
        val t = title.replace("\"", "'").replace("\n", " ").replace("\\", "")
        return head + js1.replace("__BP__", bp).replace("__TITLE__", t) + js2 + tailHtml
    }

    fun generateCustom(topic: String, details: String): Result {
        tryLocal(topic + " " + details)?.let { return it }
        val key = vault.getGroqKey()
        if (key.isBlank()) {
            return Result(buildHtml("Offline", Blueprints.lung()), "Groq key missing; showing Lung hologram instead.", false)
        }
        val prompt = """
            Create a JSON blueprint for an interactive hologram explorer of: "$topic".
            Extra details: "$details".
            Schema: {"title":"...","root":[PART,...]}
            PART = {"id":"unique_id","name":"Display Name","x":0.0-1.0,"y":0.0-1.0,"w":0.05-0.9,"h":0.05-0.9,"desc":"1 short line", "children": OPTIONAL array of PART (same schema, coords 0..1 local to this level)}
            Rules:
            - Root parts fit inside the canvas: x+w <= 1, y+h <= 1.
            - Prefer 4-8 root parts; add children for main parts (2-5 each); deeper nesting optional.
            - children coords are 0..1 (they fill screen when user taps that part).
            - IDs unique lowercase with underscores.
            - desc: short Hinglish/English explanation (max 12 words).
            - Return ONLY raw JSON, no markdown fences, no extra text.
        """.trimIndent()
        return try {
            val body = JSONObject()
                .put("model", "llama-3.3-70b-versatile")
                .put("temperature", 0.2)
                .put("max_tokens", 2400)
                .put("messages", JSONArray()
                    .put(JSONObject().put("role", "system").put("content", "You output only valid raw JSON, no markdown."))
                    .put(JSONObject().put("role", "user").put("content", prompt)))
            val req = Request.Builder()
                .url("https://api.groq.com/openai/v1/chat/completions")
                .header("Authorization", "Bearer $key")
                .post(body.toString().toRequestBody(jsonType)).build()
            client.newCall(req).execute().use { resp ->
                if (!resp.isSuccessful) {
                    return Result(buildHtml("Fallback", Blueprints.lung()), "LLM hologram HTTP ${resp.code}; showing lung instead.", false)
                }
                val raw = JSONObject(resp.body?.string().orEmpty())
                    .getJSONArray("choices").getJSONObject(0)
                    .getJSONObject("message").getString("content")
                val json = cleanJson(raw)
                val obj = try { JSONObject(json) } catch (_: Exception) { null }
                if (obj == null || !obj.has("root") || obj.optJSONArray("root")?.length() == 0) {
                    return Result(buildHtml("Fallback", Blueprints.lung()), "LLM JSON invalid; showing lung instead.", false)
                }
                val title = obj.optString("title", topic)
                Result(buildHtml(title, json), "HOLOGRAM: $title — tap parts to zoom inside, use EXPLODE.", true)
            }
        } catch (e: Exception) {
            Result(buildHtml("Fallback", Blueprints.lung()), "Hologram error: ${e.message}", false)
        }
    }

    private fun cleanJson(raw: String): String {
        var s = raw.trim()
        s = s.replace(Regex("""^```[a-zA-Z]*\s*"""), "")
        s = s.replace(Regex("""\s*```$"""), "")
        val i1 = s.indexOf("{")
        val i2 = s.lastIndexOf("}")
        if (i1 >= 0 && i2 > i1) s = s.substring(i1, i2 + 1)
        return s.trim()
    }
}
