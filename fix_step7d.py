tail = r'''
    private fun runToolLoop(apiKey: String, userPrompt: String, history: List<Pair<String, String>>): AiResult {
        val messages = JSONArray()
        messages.put(JSONObject().put("role", "system").put("content", buildPrompt()))
        for ((role, content) in history) {
            messages.put(JSONObject().put("role", role).put("content", content))
        }
        messages.put(JSONObject().put("role", "user").put("content", userPrompt))
        for (round in 0 until 4) {
            when (val turn = callGroqTurn(apiKey, "llama-3.3-70b-versatile", messages)) {
                is Turn.Text -> return AiResult.Success(turn.content, "llama-3.3-70b")
                is Turn.Err -> return AiResult.Error(turn.msg)
                is Turn.Calls -> {
                    val tcArr = JSONArray()
                    for (c in turn.list) {
                        tcArr.put(
                            JSONObject().put("id", c.id).put("type", "function")
                                .put("function", JSONObject().put("name", c.name).put("arguments", c.args))
                        )
                    }
                    messages.put(
                        JSONObject().put("role", "assistant")
                            .put("content", JSONObject.NULL).put("tool_calls", tcArr)
                    )
                    for (c in turn.list) {
                        val r = executor.execute(c.name, c.args)
                        messages.put(
                            JSONObject().put("role", "tool")
                                .put("tool_call_id", c.id).put("content", r)
                        )
                    }
                }
            }
        }
        return AiResult.Error("Tool loop exceeded.")
    }

    private fun callGroqTurn(apiKey: String, model: String, messages: JSONArray): Turn {
        return try {
            val body = JSONObject()
                .put("model", model).put("messages", messages)
                .put("tools", ToolRegistry.toGroqToolsJson())
                .put("tool_choice", "auto")
                .put("temperature", 0.4).put("max_tokens", 500)
            val req = Request.Builder()
                .url("https://api.groq.com/openai/v1/chat/completions")
                .header("Authorization", "Bearer $apiKey")
                .post(body.toString().toRequestBody(jsonType))
                .build()
            client.newCall(req).execute().use { resp ->
                val raw = resp.body?.string().orEmpty()
                if (!resp.isSuccessful) return Turn.Err("Groq HTTP ${resp.code}")
                val msg = JSONObject(raw).getJSONArray("choices").getJSONObject(0).getJSONObject("message")
                val tc = msg.optJSONArray("tool_calls")
                if (tc != null && tc.length() > 0) {
                    val list = mutableListOf<ToolCall>()
                    for (i in 0 until tc.length()) {
                        val t = tc.getJSONObject(i)
                        val fn = t.getJSONObject("function")
                        list.add(ToolCall(t.optString("id", "call_$i"), fn.optString("name"), fn.optString("arguments", "{}")))
                    }
                    return Turn.Calls(list)
                }
                val content = msg.optString("content", "").trim()
                if (content.isBlank()) return Turn.Err("Empty reply")
                Turn.Text(content)
            }
        } catch (e: Exception) {
            Turn.Err("Groq error: ${e.message}")
        }
    }

    private fun geminiText(apiKey: String, prompt: String, history: List<Pair<String, String>>): AiResult {
        return try {
            val contents = JSONArray()
            for ((role, content) in history) {
                val r = if (role == "assistant") "model" else "user"
                contents.put(JSONObject().put("role", r).put("parts", JSONArray().put(JSONObject().put("text", content))))
            }
            contents.put(JSONObject().put("role", "user").put("parts", JSONArray().put(JSONObject().put("text", prompt))))
            val body = JSONObject()
                .put("system_instruction", JSONObject().put("parts", JSONArray().put(JSONObject().put("text", buildPrompt()))))
                .put("contents", contents)
            val url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=$apiKey"
            val req = Request.Builder().url(url).post(body.toString().toRequestBody(jsonType)).build()
            client.newCall(req).execute().use { resp ->
                val raw = resp.body?.string().orEmpty()
                if (!resp.isSuccessful) return AiResult.Error("Gemini HTTP ${resp.code}")
                val txt = JSONObject(raw).getJSONArray("candidates").getJSONObject(0)
                    .getJSONObject("content").getJSONArray("parts").getJSONObject(0)
                    .getString("text").trim()
                AiResult.Success(txt, "gemini-2.5-flash (no tools)")
            }
        } catch (e: Exception) {
            AiResult.Error("Gemini error: ${e.message}")
        }
    }
}
'''
with open("app/src/main/java/com/smilespreader05/jarvis/NeuralBrain.kt", "a", encoding="utf-8") as f:
    f.write(tail)
print("appended NeuralBrain.kt part 2")
