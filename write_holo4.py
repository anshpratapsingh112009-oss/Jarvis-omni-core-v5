tail = r'''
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
'''
with open("app/src/main/java/com/smilespreader05/jarvis/HologramEngine.kt", "a", encoding="utf-8") as f:
    f.write(tail)
print("appended HologramEngine.kt part 2")
