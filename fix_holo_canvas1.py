content = r'''package com.smilespreader05.jarvis

import org.json.JSONObject

class HologramEngine(private val vault: VaultManager) {

    data class Result(val html: String, val summary: String, val usedLlm: Boolean)

    fun tryLocal(topic: String): Result? {
        val t = topic.lowercase()
        val bp = when {
            t.contains("lung") || t.contains("respir") || t.contains("fefda") || t.contains("breath") -> Blueprints.lung()
            t.contains("engine") || t.contains("piston") || t.contains("cylinder") || t.contains("car") -> Blueprints.engine()
            t.contains("heart") || t.contains("dil") || t.contains("blood") -> BlueprintsExtra.heart()
            t.contains("gear") || t.contains("pulley") || t.contains("mechanism") || t.contains("belt") -> BlueprintsExtra.gear()
            else -> return null
        }
        val title = JSONObject(bp).optString("title", "Hologram")
        return Result(
            buildHtml(title, bp),
            "HOLOGRAM: $title — tap any glowing part to zoom inside. Use EXPLODE to disassemble.",
            false
        )
    }

    fun generateCustom(topic: String, details: String): Result {
        tryLocal(topic + " " + details)?.let { return it }
        val prompt = """
            Create a JSON blueprint for an interactive hologram explorer of: "$topic".
            Extra details: "$details".
            Schema: {"title":"...","root":[PART,...]}
            PART = {"id":"unique_id","name":"Display Name","x":0.0-1.0,"y":0.0-1.0,"w":0.05-0.9,"h":0.05-0.9,"desc":"1 short line","children": OPTIONAL array of PART}
            Rules: root parts x+w<=1, y+h<=1; 4-8 root parts; children coords 0..1.
            Return ONLY raw JSON, no markdown.
        """.trimIndent()
        return try {
            val sys = "You output only valid raw JSON, no markdown."
            val raw = SmartRouter.completeRaw(vault, sys, prompt, maxTokens = 2400)
            val json = cleanJson(raw)
            val obj = try { JSONObject(json) } catch (_: Exception) { null }
            if (obj == null || !obj.has("root") || obj.optJSONArray("root")?.length() == 0) {
                return Result(buildHtml("Fallback", Blueprints.lung()), "LLM JSON invalid; showing lung instead.", false)
            }
            val title = obj.optString("title", topic)
            Result(buildHtml(title, json), "HOLOGRAM: $title — tap parts to zoom inside, use EXPLODE.", true)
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
'''
open("app/src/main/java/com/smilespreader05/jarvis/HologramEngine.kt", "w", encoding="utf-8").write(content)
print("wrote HologramEngine.kt part 1")
