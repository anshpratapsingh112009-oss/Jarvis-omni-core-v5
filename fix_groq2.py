# 1. NeuralStreamer: catch error and retry without tools
ns = "app/src/main/java/com/smilespreader05/jarvis/NeuralStreamer.kt"
s = open(ns, encoding="utf-8").read()
if "outcomeWithoutTools" not in s:
    old = '''                val outcome = streamer.streamChat(apiKey, model, messages, ToolRegistry.toGroqToolsJson()) { sentence ->
                    onSentence(sentence)
                }'''
    new = '''                val outcome = try {
                    streamer.streamChat(apiKey, model, messages, ToolRegistry.toGroqToolsJson()) { sentence ->
                        onSentence(sentence)
                    }
                } catch (e: Exception) {
                    try {
                        streamer.streamChat(apiKey, "llama-3.3-70b-versatile", messages, null) { sentence ->
                            onSentence(sentence)
                        }
                    } catch (e2: Exception) {
                        throw e2
                    }
                }'''
    if old in s:
        s = s.replace(old, new)
        open(ns, "w", encoding="utf-8").write(s)
        print("patched NeuralStreamer fallback")
    else:
        print("WARN: NeuralStreamer block not found")

# 2. NeuralBrain: if callGroqTurn with tools fails HTTP 400, retry without tools
nb = "app/src/main/java/com/smilespreader05/jarvis/NeuralBrain.kt"
n = open(nb, encoding="utf-8").read()
if "retryNoTools" not in n:
    old_call = '''            val body = JSONObject()
                .put("model", model).put("messages", messages)
                .put("tools", ToolRegistry.toGroqToolsJson())
                .put("tool_choice", "auto")
                .put("temperature", 0.4).put("max_tokens", 500)'''
    new_call = '''            val body = JSONObject()
                .put("model", model).put("messages", messages)
                .put("tools", ToolRegistry.toGroqToolsJson())
                .put("tool_choice", "auto")
                .put("temperature", 0.4).put("max_tokens", 500)
            // retry helper handled below if HTTP 400'''
    if old_call in n:
        n = n.replace(old_call, new_call)

    old_resp = '''                val raw = resp.body?.string().orEmpty()
                if (!resp.isSuccessful) return Turn.Err("Groq HTTP ${resp.code}")'''
    new_resp = '''                val raw = resp.body?.string().orEmpty()
                if (!resp.isSuccessful) {
                    if (resp.code == 400) {
                        val noToolBody = JSONObject()
                            .put("model", model).put("messages", messages)
                            .put("temperature", 0.4).put("max_tokens", 500)
                        val req2 = Request.Builder()
                            .url("https://api.groq.com/openai/v1/chat/completions")
                            .header("Authorization", "Bearer $apiKey")
                            .post(noToolBody.toString().toRequestBody(jsonType)).build()
                        client.newCall(req2).execute().use { r2 ->
                            val raw2 = r2.body?.string().orEmpty()
                            if (!r2.isSuccessful) return Turn.Err("Groq HTTP ${r2.code}")
                            val c2 = JSONObject(raw2).getJSONArray("choices").getJSONObject(0)
                                .getJSONObject("message").optString("content", "").trim()
                            if (c2.isBlank()) return Turn.Err("Empty reply")
                            return Turn.Text(c2)
                        }
                    }
                    return Turn.Err("Groq HTTP ${resp.code}")
                }'''
    if old_resp in n:
        n = n.replace(old_resp, new_resp)
        open(nb, "w", encoding="utf-8").write(n)
        print("patched NeuralBrain 400 retry without tools")
    else:
        print("WARN: NeuralBrain resp block not found")
