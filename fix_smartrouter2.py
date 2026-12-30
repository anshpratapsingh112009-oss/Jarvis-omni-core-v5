tail = r'''
    private fun pickGroqModels(apiKey: String, complex: Boolean): List<String> {
        val pref = if (complex) listOf(
            "openai/gpt-oss-120b", "openai/gpt-oss-20b",
            "llama-3.3-70b-versatile", "qwen/qwen3-32b"
        ) else listOf(
            "openai/gpt-oss-20b", "llama-3.1-8b-instant",
            "openai/gpt-oss-120b", "gemma2-9b-it"
        )
        val avail = fetchGroqModels(apiKey)
        if (avail.isNotEmpty()) {
            val set = avail.toSet()
            val picked = pref.filter { it in set }.toMutableList()
            for (m in avail) {
                if (picked.size >= 3) break
                if (m !in picked && !m.contains("vision") && !m.contains("guard")) picked.add(m)
            }
            if (picked.isNotEmpty()) return picked.take(3)
        }
        return pref.take(3)
    }

    private fun fetchGeminiModels(apiKey: String): List<String> {
        val cid = apiKey.hashCode().toString() + apiKey.takeLast(4)
        geminiCache[cid]?.let { return it }
        return try {
            val url = "https://generativelanguage.googleapis.com/v1beta/models?key=$apiKey"
            val req = Request.Builder().url(url).build()
            client.newCall(req).execute().use { resp ->
                if (!resp.isSuccessful) return emptyList()
                val arr = JSONObject(resp.body?.string().orEmpty()).optJSONArray("models") ?: return emptyList()
                val list = mutableListOf<String>()
                for (i in 0 until arr.length()) {
                    val o = arr.getJSONObject(i)
                    val name = o.optString("name", "").removePrefix("models/")
                    val methods = o.optJSONArray("supportedGenerationMethods")
                    var ok = false
                    if (methods != null) {
                        for (j in 0 until methods.length()) {
                            if (methods.optString(j) == "generateContent") { ok = true; break }
                        }
                    }
                    if (ok && name.contains("gemini") &&
                        !name.contains("embedding") && !name.contains("aqa") && !name.contains("tts")
                    ) list.add(name)
                }
                val sorted = list.sortedBy { m ->
                    when {
                        m == "gemini-2.5-flash" -> 0
                        m == "gemini-2.0-flash" -> 1
                        m.contains("2.5-flash") -> 2
                        m.contains("2.0-flash") -> 3
                        m.contains("flash") -> 4
                        else -> 5
                    }
                }
                if (sorted.isNotEmpty()) geminiCache[cid] = sorted
                sorted
            }
        } catch (_: Exception) { emptyList() }
    }

    private fun pickGeminiModels(apiKey: String): List<String> {
        val pref = listOf(
            "gemini-2.5-flash", "gemini-2.0-flash",
            "gemini-2.5-flash-lite", "gemini-flash-latest"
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

    fun candidates(
        vault: VaultManager,
        prompt: String,
        wantTools: Boolean,
        needsSim: Boolean,
        preferStream: Boolean
    ): List<Candidate> {
        val groqKeys = vault.getGroqKeys()
        val gemKeys = vault.getGeminiKeys()
        val complex = isComplex(prompt, needsSim)
        val order = mutableListOf<Candidate>()

        if (groqKeys.isNotEmpty()) {
            val start = if (groqKeys.size > 1) rr.getAndIncrement() % groqKeys.size else 0
            for (i in groqKeys.indices) {
                val k = groqKeys[(start + i) % groqKeys.size]
                for (m in pickGroqModels(k, complex)) {
                    order.add(Candidate("groq", m, k, wantTools, preferStream))
                }
            }
        }
        if (gemKeys.isNotEmpty()) {
            val start = if (gemKeys.size > 1) rr.getAndIncrement() % gemKeys.size else 0
            for (i in gemKeys.indices) {
                val k = gemKeys[(start + i) % gemKeys.size]
                for (m in pickGeminiModels(k)) {
                    order.add(Candidate("gemini", m, k, false, false))
                }
            }
        }
        val healthy = order.filter { isHealthy(it.provider, it.model, it.apiKey) }
        return if (healthy.isNotEmpty()) healthy + order.filterNot { it in healthy } else order
    }
'''
with open("app/src/main/java/com/smilespreader05/jarvis/SmartRouter.kt", "a", encoding="utf-8") as f:
    f.write(tail)
print("appended SmartRouter.kt part 2")
