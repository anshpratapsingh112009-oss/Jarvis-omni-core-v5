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
        var lastErr = "All AI keys failed"
        for (c in list) {
            try {
                val text = when (c.provider) {
                    "groq" -> callGroqRaw(c.apiKey, c.model, systemPrompt, userPrompt, maxTokens)
                    "gemini" -> callGeminiText(c.apiKey, systemPrompt, userPrompt)
                    else -> ""
                }
                if (text.isNotBlank()) {
                    markSuccess(c.provider, c.model, c.apiKey)
                    return text
                }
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
    ): String {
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
            .post(body.toString().toRequestBody(jsonType)).build()
        client.newCall(req).execute().use { resp ->
            val raw = resp.body?.string().orEmpty()
            if (!resp.isSuccessful) throw RuntimeException("Groq HTTP ${resp.code}: ${raw.take(160)}")
            val choices = JSONObject(raw).optJSONArray("choices") ?: throw RuntimeException("No choices")
            if (choices.length() == 0) throw RuntimeException("Empty choices")
            return choices.getJSONObject(0).getJSONObject("message").optString("content", "").trim()
        }
    }
'''
with open("app/src/main/java/com/smilespreader05/jarvis/SmartRouter.kt", "a", encoding="utf-8") as f:
    f.write(tail)
print("appended SmartRouter.kt part 3")
