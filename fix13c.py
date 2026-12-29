content = r'''package com.smilespreader05.jarvis

class SimulationEngine(private val vault: VaultManager) {

    data class SimResult(val html: String, val summary: String, val usedLlm: Boolean)

    fun tryLocal(topic: String, details: String): SimResult? {
        val t = (topic + " " + details).lowercase()
        return when {
            t.contains("lung") || t.contains("fefda") || t.contains("respir") || t.contains("breathing") ->
                SimResult(lungHtml(), "Human Lung Simulator opened.", false)
            t.contains("engine") || t.contains("piston") || t.contains("ic engine") ->
                SimResult(engineHtml(), "4-Stroke Car Engine Simulator opened.", false)
            t.contains("chemical") || t.contains("mix") || t.contains("reaction") || t.contains("acid") || t.contains("base") ->
                SimResult(chemicalHtml(details.ifBlank { "HCl + NaOH" }), "Chemical Mixer opened.", false)
            t.contains("heart") || t.contains("dil") || t.contains("blood") ->
                SimResult(heartHtml(), "Heart Pumping Simulator opened.", false)
            t.contains("gear") || t.contains("pulley") || t.contains("mechanism") || t.contains("lever") ->
                SimResult(gearHtml(), "Gear & Pulley Simulator opened.", false)
            else -> null
        }
    }

    private fun baseCss(): String = """
        *{box-sizing:border-box;margin:0;padding:0}
        html,body{width:100%;height:100%;background:#04071a;color:#E0F7FA;font-family:system-ui,sans-serif;padding:10px;overflow:hidden}
        h2{color:#00E5FF;margin:0 0 6px;font-size:17px;text-align:center}
        canvas{width:100%;height:calc(100vh - 190px);max-height:62vh;background:#111631;border:1px solid #00E5FF55;border-radius:12px;display:block;margin:6px auto;touch-action:none}
        .row{display:flex;gap:8px;flex-wrap:wrap;justify-content:center;margin:6px 0}
        button{background:#00E5FF;color:#0A0E27;border:0;padding:8px 14px;border-radius:8px;font-weight:700}
        input[type=range]{width:70%} label{font-size:12px;color:#80DEEA}
        .box{background:#111631;border:1px solid #00E5FF33;border-radius:10px;padding:8px 10px;font-size:12px;line-height:1.45;margin-top:6px}
    """.trimIndent()

    fun generateOnlineOrFallback(topic: String, details: String): SimResult {
        // Online-first: generate custom interactive HTML5 simulator for ANY topic
        try {
            val sys = """
                You output ONLY raw runnable HTML5 code, starting with <!DOCTYPE html>. No markdown fences, no explanations.
            """.trimIndent()
            val user = """
                Build a mobile full-screen interactive HTML5 Canvas/SVG simulator for: "$topic".
                Extra details: "$details".
                Requirements:
                - Dark theme #04071a, cyan #00E5FF accents.
                - <meta name="viewport" content="width=device-width,initial-scale=1.0,maximum-scale=1.0,user-scalable=no">
                - Canvas fills width and ~60-65vh height, responsive on resize.
                - Interactive sliders/buttons to control the simulation (speed, mix, pressure, zoom, etc.).
                - Labels, live values, and bottom info box explaining concept and exact answer/equation/result.
                - If chemical mixing, show balanced chemical equation + products + visual beaker/bubbles/color change.
                - If anatomy/mechanical, show labeled animated cross-section with parts and working motion.
                - Keep under 150 lines, zero external dependencies.
            """.trimIndent()
            val raw = SmartRouter.completeRaw(vault, sys, user, maxTokens = 2000)
            val clean = cleanHtml(raw)
            if (clean.contains("<html", true) && (clean.contains("<canvas", true) || clean.contains("<svg", true))) {
                return SimResult(clean, "ONLINE SIMULATOR READY: $topic — full screen interactive.", true)
            }
        } catch (_: Exception) {
            // fall through to local fallback
        }
        tryLocal(topic, details)?.let { return it }
        return SimResult(
            chemicalHtml(details.ifBlank { topic }),
            "Offline fallback simulator opened for $topic.",
            false
        )
    }

    fun generateCustomWithLlm(topic: String, details: String): SimResult =
        generateOnlineOrFallback(topic, details)

    private fun cleanHtml(raw: String): String {
        var s = raw.trim()
        s = s.replace(Regex("""^```[a-zA-Z]*\s*"""), "")
        s = s.replace(Regex("""\s*```$"""), "")
        val idx = s.indexOf("<!DOCTYPE", ignoreCase = true)
        if (idx > 0) s = s.substring(idx)
        val idx2 = s.indexOf("<html", ignoreCase = true)
        if (idx == -1 && idx2 > 0) s = s.substring(idx2)
        if (!s.contains("name=\"viewport\"", true)) {
            s = s.replace("<head>", "<head><meta name=\"viewport\" content=\"width=device-width,initial-scale=1.0\">", ignoreCase = true)
        }
        return s.trim()
    }
'''
open("app/src/main/java/com/smilespreader05/jarvis/SimulationEngine.kt", "w", encoding="utf-8").write(content)
print("wrote SimulationEngine.kt part 1")
