package com.smilespreader05.jarvis

import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONArray
import org.json.JSONObject
import java.util.concurrent.TimeUnit

class GroqStreamer {
    data class ToolCall(val id: String, val name: String, val args: String)
    data class StreamOutcome(val text: String, val toolCalls: List<ToolCall>)

    private val client = OkHttpClient.Builder()
        .connectTimeout(15, TimeUnit.SECONDS)
        .readTimeout(60, TimeUnit.SECONDS).build()
    private val jsonType = "application/json; charset=utf-8".toMediaType()

    private fun extractSentences(buffer: StringBuilder, final: Boolean): List<String> {
        val out = mutableListOf<String>()
        while (true) {
            val s = buffer.toString()
            var cut = -1
            for (i in 0 until s.length - 1) {
                val c = s[i]
                if (c == '.' || c == '!' || c == '?' || c == '।' || c == '\n') {
                    if (s[i + 1].isWhitespace()) { cut = i + 1; break }
                }
            }
            if (cut == -1) break
            val sentence = s.substring(0, cut).trim()
            if (sentence.isNotEmpty()) out.add(sentence)
            buffer.delete(0, cut)
        }
        if (final && buffer.isNotBlank()) {
            out.add(buffer.toString().trim())
            buffer.setLength(0)
        }
        return out
    }

    fun streamChat(
        apiKey: String,
        model: String,
        messages: JSONArray,
        tools: JSONArray?,
        onSentence: (String) -> Unit
    ): StreamOutcome {
        val bodyObj = JSONObject()
            .put("model", model)
            .put("messages", messages)
            .put("temperature", 0.5)
            .put("max_tokens", 500)
            .put("stream", true)
        if (tools != null) bodyObj.put("tools", tools).put("tool_choice", "auto")

        val req = Request.Builder()
            .url("https://api.groq.com/openai/v1/chat/completions")
            .header("Authorization", "Bearer $apiKey")
            .post(bodyObj.toString().toRequestBody(jsonType))
            .build()

        val fullText = StringBuilder()
        val buffer = StringBuilder()
        val toolCalls = mutableMapOf<Int, JSONObject>()

        client.newCall(req).execute().use { resp ->
            if (!resp.isSuccessful) {
                val code = resp.code
                val err = resp.body?.string().orEmpty()
                if (code == 400 && tools != null) {
                    return streamChat(apiKey, model, messages, null, onSentence)
                }
                if (code == 400 && model == "llama-3.1-8b-instant") {
                    return streamChat(apiKey, "llama-3.3-70b-versatile", messages, null, onSentence)
                }
                throw RuntimeException("Groq stream HTTP $code: ${err.take(200)}")
            }
            val source = resp.body?.source() ?: throw RuntimeException("Empty stream")
            while (!source.exhausted()) {
                val line = source.readUtf8Line() ?: break
                if (!line.startsWith("data:")) continue
                val data = line.removePrefix("data:").trim()
                if (data.isEmpty() || data == "[DONE]") continue
                val json = try { JSONObject(data) } catch (_: Exception) { continue }
                val choices = json.optJSONArray("choices") ?: continue
                if (choices.length() == 0) continue
                val delta = choices.getJSONObject(0).optJSONObject("delta") ?: continue
                val content = delta.optString("content", "")
                if (content.isNotEmpty()) {
                    fullText.append(content)
                    buffer.append(content)
                    for (s in extractSentences(buffer, false)) onSentence(s)
                }
                val tc = delta.optJSONArray("tool_calls")
                if (tc != null) {
                    for (i in 0 until tc.length()) {
                        val item = tc.getJSONObject(i)
                        val idx = item.optInt("index", 0)
                        val acc = toolCalls.getOrPut(idx) { JSONObject().put("id", "").put("name", "").put("args", "") }
                        val idPart = item.optString("id", "")
                        if (idPart.isNotEmpty()) acc.put("id", idPart)
                        val fn = item.optJSONObject("function")
                        if (fn != null) {
                            val nm = fn.optString("name", "")
                            if (nm.isNotEmpty()) acc.put("name", nm)
                            val argPart = fn.optString("arguments", "")
                            if (argPart.isNotEmpty()) acc.put("args", acc.getString("args") + argPart)
                        }
                    }
                }
            }
        }
        for (s in extractSentences(buffer, true)) onSentence(s)
        val calls = toolCalls.values.map { o ->
            ToolCall(
                o.optString("id", "").ifBlank { "call_${System.currentTimeMillis()}" },
                o.optString("name", ""),
                o.optString("args", "{}")
            )
        }.filter { it.name.isNotBlank() }
        return StreamOutcome(fullText.toString().trim(), calls)
    }
}
