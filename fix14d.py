tail = r'''
    fun callGeminiChat(
        apiKey: String,
        systemPrompt: String,
        history: List<Pair<String, String>>,
        prompt: String
    ): String {
        val models = listOf("gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash")
        var lastErr = "Gemini failed"
        for (m in models) {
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
print("appended SmartRouter.kt part 4")
