p = "app/src/main/java/com/smilespreader05/jarvis/HologramEngine.kt"
s = open(p, encoding="utf-8").read()
i_prompt = s.find('val prompt = """')
i_try = s.find("return try {", i_prompt)
i_clean = s.find("private fun cleanJson", i_try)
if i_prompt != -1 and i_try != -1 and i_clean != -1:
    new_block = r'''return try {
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

    '''
    s = s[:i_try] + new_block + s[i_clean:]
    open(p, "w", encoding="utf-8").write(s)
    print("patched HologramEngine to use SmartRouter")
else:
    print("WARN: HologramEngine markers not found", i_prompt, i_try, i_clean)
