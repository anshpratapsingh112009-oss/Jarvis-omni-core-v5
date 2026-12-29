p = "app/src/main/java/com/smilespreader05/jarvis/SmartRouter.kt"
s = open(p, encoding="utf-8").read()

if "geminiModelCache" not in s:
    s = s.replace(
        "private val modelCache = ConcurrentHashMap<String, List<String>>()",
        "private val modelCache = ConcurrentHashMap<String, List<String>>()\n    private val geminiModelCache = ConcurrentHashMap<String, List<String>>()"
    )

old_models = 'val models = listOf("gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash")'
new_models = 'val models = pickGeminiModels(apiKey)'

if old_models in s:
    s = s.replace(old_models, new_models)
    print("patched callGeminiChat models -> dynamic")
else:
    print("WARN: old_models line not found (may already be patched)")

helpers = '''
    private fun fetchGeminiModels(apiKey: String): List<String> {
        val id = apiKey.hashCode().toString() + apiKey.takeLast(4)
        geminiModelCache[id]?.let { return it }
        return try {
            val url = "https://generativelanguage.googleapis.com/v1beta/models?key=$apiKey"
            val req = Request.Builder().url(url).build()
            client.newCall(req).execute().use { resp ->
                if (!resp.isSuccessful) return emptyList()
                val raw = resp.body?.string().orEmpty()
                val arr = JSONObject(raw).optJSONArray("models") ?: return emptyList()
                val list = mutableListOf<String>()
                for (i in 0 until arr.length()) {
                    val o = arr.getJSONObject(i)
                    val name = o.optString("name", "").removePrefix("models/")
                    val methods = o.optJSONArray("supportedGenerationMethods")
                    var supports = false
                    if (methods != null) {
                        for (j in 0 until methods.length()) {
                            if (methods.optString(j) == "generateContent") { supports = true; break }
                        }
                    }
                    if (supports && name.contains("gemini") &&
                        !name.contains("embedding") && !name.contains("aqa") &&
                        !name.contains("tts") && !name.contains("native-audio")
                    ) {
                        list.add(name)
                    }
                }
                val prioritized = list.sortedBy { m ->
                    when {
                        m == "gemini-2.5-flash" -> 0
                        m == "gemini-2.0-flash" -> 1
                        m.contains("2.5-flash") -> 2
                        m.contains("2.0-flash") -> 3
                        m.contains("flash") -> 4
                        else -> 5
                    }
                }
                if (prioritized.isNotEmpty()) geminiModelCache[id] = prioritized
                prioritized
            }
        } catch (_: Exception) { emptyList() }
    }

    private fun pickGeminiModels(apiKey: String): List<String> {
        val pref = listOf(
            "gemini-2.5-flash",
            "gemini-2.0-flash",
            "gemini-2.5-flash-lite",
            "gemini-flash-latest",
            "gemini-2.0-flash-lite"
        )
        val avail = fetchGeminiModels(apiKey)
        if (avail.isNotEmpty()) {
            val set = avail.toSet()
            val picked = pref.filter { it in set }.toMutableList()
            for (m in avail) {
                if (picked.size >= 3) break
                if (m !in picked) picked.add(m)
            }
            if (picked.isNotEmpty()) return picked.take(3)
        }
        return pref.take(3)
    }
'''

marker = "    fun callGeminiChat("
if "pickGeminiModels" not in s:
    if marker in s:
        s = s.replace(marker, helpers + "\n" + marker)
        print("inserted pickGeminiModels helpers")
    else:
        print("WARN: callGeminiChat marker not found")
else:
    print("pickGeminiModels already present")

open(p, "w", encoding="utf-8").write(s)
print("SmartRouter patched")
