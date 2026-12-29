tail = r'''
    private fun fetchAvailableGroqModels(apiKey: String): List<String> {
        val id = apiKey.hashCode().toString() + apiKey.takeLast(4)
        modelCache[id]?.let { return it }
        return try {
            val req = Request.Builder()
                .url("https://api.groq.com/openai/v1/models")
                .header("Authorization", "Bearer $apiKey")
                .build()
            client.newCall(req).execute().use { resp ->
                if (!resp.isSuccessful) return emptyList()
                val raw = resp.body?.string().orEmpty()
                val arr = JSONObject(raw).optJSONArray("data") ?: return emptyList()
                val list = mutableListOf<String>()
                for (i in 0 until arr.length()) {
                    val m = arr.getJSONObject(i).optString("id", "")
                    if (m.isNotBlank()) list.add(m)
                }
                if (list.isNotEmpty()) modelCache[id] = list
                list
            }
        } catch (_: Exception) { emptyList() }
    }

    private fun pickModels(apiKey: String, complex: Boolean): List<String> {
        val preferred = if (complex) listOf(
            "openai/gpt-oss-120b",
            "openai/gpt-oss-20b",
            "qwen/qwen3-32b",
            "qwen/qwen3-27b",
            "qwen/qwen3.6-27b",
            "deepseek-r1-distill-llama-70b",
            "llama-3.3-70b-versatile",
            "llama3-70b-8192",
            "mixtral-8x7b-32768"
        ) else listOf(
            "openai/gpt-oss-20b",
            "openai/gpt-oss-120b",
            "llama-3.1-8b-instant",
            "gemma2-9b-it",
            "llama3-8b-8192",
            "qwen/qwen3-32b"
        )
        val avail = fetchAvailableGroqModels(apiKey)
        if (avail.isNotEmpty()) {
            val availSet = avail.toSet()
            val picked = preferred.filter { it in availSet }.toMutableList()
            for (m in avail) {
                if (picked.size >= 4) break
                if (m !in picked && !m.contains("whisper") && !m.contains("tts")) picked.add(m)
            }
            if (picked.isNotEmpty()) return picked.take(4)
        }
        return preferred.take(4)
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
                val models = pickModels(k, complex)
                for (m in models) order.add(Candidate("groq", m, k, wantTools, preferStream))
            }
        }
        if (gemKeys.isNotEmpty()) {
            val start = if (gemKeys.size > 1) rr.getAndIncrement() % gemKeys.size else 0
            for (i in gemKeys.indices) {
                val k = gemKeys[(start + i) % gemKeys.size]
                order.add(Candidate("gemini", "gemini-2.5-flash", k, false, false))
            }
        }
        val healthy = order.filter { isHealthy(it.provider, it.model, it.apiKey) }
        return if (healthy.isNotEmpty()) healthy + order.filterNot { it in healthy } else order
    }
'''
with open("app/src/main/java/com/smilespreader05/jarvis/SmartRouter.kt", "a", encoding="utf-8") as f:
    f.write(tail)
print("appended SmartRouter.kt part 2")
