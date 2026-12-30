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
            .post(body.toString().toRequestBody(jsonType))
            .build()
        client.newCall(req).execute().use { resp ->
            val raw = resp.body?.string().orEmpty()
            if (!resp.isSuccessful) throw RuntimeException("Groq HTTP ${resp.code}: ${raw.take(160)}")
            val arr = JSONObject(raw).optJSONArray("choices") ?: throw RuntimeException("No choices")
            if (arr.length() == 0) throw RuntimeException("Empty choices")
            return arr.getJSONObject(0).getJSONObject("message").optString("content", "").trim()
        }
    }

    fun callGeminiChat(
        apiKey: String,
        systemPrompt: String,
        history: List<Pair<String, String>>,
        prompt: String
    ): String {
        var lastErr = "Gemini failed"
        for (m in pickGeminiModels(apiKey)) {
            try {
                val text = callGeminiRawWithModel(apiKey, m, systemPrompt, history, prompt)
                if (text.isNotBlank()) {
                    markSuccess("gemini", m, apiKey)
                    return text
                }
            } catch (e: Exception) {
                val msg = e.message ?: "Gemini error"
                val code = Regex("HTTP (\\d+)").find(msg)?.groupValues?.get(1)?.toIntOrNull() ?: 500
                markFailure("gemini", m, apiKey, code)
                lastErr = msg
                if (code == 401 || code == 403) break
            }
        }
        throw RuntimeException(lastErr)
    }

    fun callGeminiText(apiKey: String, systemPrompt: String, userPrompt: String): String =
        callGeminiChat(apiKey, systemPrompt, emptyList(), userPrompt)

    private fun callGeminiRawWithModel(
        apiKey: String,
        model: String,
        systemPrompt: String,
        history: List<Pair<String, String>>,
        prompt: String
    ): String {
        val contents = JSONArray()
        for ((r, c) in history) {
            val role = if (r == "assistant") "model" else "user"
            contents.put(JSONObject().put("role", role)
                .put("parts", JSONArray().put(JSONObject().put("text", c))))
        }
        contents.put(JSONObject().put("role", "user")
            .put("parts", JSONArray().put(JSONObject().put("text", prompt))))

        val body = JSONObject()
            .put("system_instruction", JSONObject().put("parts", JSONArray().put(JSONObject().put("text", systemPrompt))))
            .put("contents", contents)

        val url = "https://generativelanguage.googleapis.com/v1beta/models/$model:generateContent?key=$apiKey"
        val req = Request.Builder().url(url).post(body.toString().toRequestBody(jsonType)).build()
        client.newCall(req).execute().use { resp ->
            val raw = resp.body?.string().orEmpty()
            if (!resp.isSuccessful) throw RuntimeException("Gemini HTTP ${resp.code}: ${raw.take(160)}")
            return JSONObject(raw).getJSONArray("candidates").getJSONObject(0)
                .getJSONObject("content").getJSONArray("parts").getJSONObject(0)
                .optString("text", "").trim()
        }
    }
}
'''
with open("app/src/main/java/com/smilespreader05/jarvis/SmartRouter.kt", "a", encoding="utf-8") as f:
    f.write(tail)
print("appended SmartRouter.kt part 3")
