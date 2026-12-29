tail = r'''
    fun completeRaw(
        vault: VaultManager,
        systemPrompt: String,
        userPrompt: String,
        maxTokens: Int = 1800,
        preferModel: String? = null
    ): String {
        val list = candidates(vault, userPrompt, wantTools = false, needsSim = true, preferStream = false)
            .let { cs ->
                if (preferModel != null) cs.sortedBy { if (it.model == preferModel) 0 else 1 } else cs
            }
        if (list.isEmpty()) throw RuntimeException("No API key in Vault")
        var lastErr = "All keys failed"
        for (c in list) {
            try {
                val pair = when (c.provider) {
                    "groq" -> callGroqRaw(c.apiKey, c.model, systemPrompt, userPrompt, maxTokens)
                    "gemini" -> callGeminiRaw(c.apiKey, systemPrompt, userPrompt)
                    else -> false to "Unknown provider"
                }
                if (pair.first && pair.second.isNotBlank()) {
                    markSuccess(c.provider, c.model, c.apiKey)
                    return pair.second
                }
                val code = Regex("HTTP (\\d+)").find(pair.second)?.groupValues?.get(1)?.toIntOrNull() ?: 400
                markFailure(c.provider, c.model, c.apiKey, code)
                lastErr = pair.second.ifBlank { "Empty response" }
            } catch (e: Exception) {
                val msg = e.message ?: "Network error"
                val code = Regex("HTTP (\\d+)").find(msg)?.groupValues?.get(1)?.toIntOrNull() ?: 500
                markFailure(c.provider, c.model, c.apiKey, code)
                lastErr = msg
            }
        }
        throw RuntimeException(lastErr)
    }

    private fun callGroqRaw(
        apiKey: String,
        model: String,
        systemPrompt: String,
        userPrompt: String,
        maxTokens: Int
    ): Pair<Boolean, String> {
        val body = JSONObject()
            .put("model", model)
            .put("temperature", 0.25)
            .put("max_tokens", maxTokens)
            .put("messages", JSONArray()
                .put(JSONObject().put("role", "system").put("content", systemPrompt))
                .put(JSONObject().put("role", "user").put("content", userPrompt))
            )
        val req = Request.Builder()
            .url("https://api.groq.com/openai/v1/chat/completions")
            .header("Authorization", "Bearer $apiKey")
            .post(body.toString().toRequestBody(jsonType))
            .build()
        client.newCall(req).execute().use { resp ->
            val raw = resp.body?.string().orEmpty()
            if (!resp.isSuccessful) return false to "Groq HTTP ${resp.code}: ${raw.take(120)}"
            val txt = JSONObject(raw)
                .getJSONArray("choices").getJSONObject(0)
                .getJSONObject("message").optString("content", "")
                .trim()
            return true to txt
        }
    }

    private fun callGeminiRaw(
        apiKey: String,
        systemPrompt: String,
        userPrompt: String
    ): Pair<Boolean, String> {
        val body = JSONObject()
            .put("system_instruction", JSONObject().put("parts", JSONArray().put(JSONObject().put("text", systemPrompt))))
            .put("contents", JSONArray()
                .put(JSONObject().put("role", "user")
                    .put("parts", JSONArray().put(JSONObject().put("text", userPrompt))))
            )
        val url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=$apiKey"
        val req = Request.Builder().url(url).post(body.toString().toRequestBody(jsonType)).build()
        client.newCall(req).execute().use { resp ->
            val raw = resp.body?.string().orEmpty()
            if (!resp.isSuccessful) return false to "Gemini HTTP ${resp.code}: ${raw.take(120)}"
            val txt = JSONObject(raw)
                .getJSONArray("candidates").getJSONObject(0)
                .getJSONObject("content")
                .getJSONArray("parts").getJSONObject(0)
                .optString("text", "").trim()
            return true to txt
        }
    }
}
'''
with open("app/src/main/java/com/smilespreader05/jarvis/SmartRouter.kt", "a", encoding="utf-8") as f:
    f.write(tail)
print("appended SmartRouter.kt part 2")
