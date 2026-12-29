package com.smilespreader05.jarvis

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONArray
import org.json.JSONObject
import java.util.concurrent.TimeUnit

class NeuralBrain(
    private val vault: VaultManager,
    private val hardware: HardwareController
) {
    private val executor = ToolExecutor(hardware)
    private val client = OkHttpClient.Builder()
        .connectTimeout(15, TimeUnit.SECONDS)
        .readTimeout(60, TimeUnit.SECONDS).build()
    private val jsonType = "application/json; charset=utf-8".toMediaType()

    sealed class AiResult {
        data class Success(val text: String, val model: String) : AiResult()
        data class Error(val message: String) : AiResult()
    }
    private data class ToolCall(val id: String, val name: String, val args: String)
    private sealed class Turn {
        data class Text(val content: String) : Turn()
        data class Calls(val list: List<ToolCall>) : Turn()
        data class Err(val msg: String) : Turn()
    }

    private val basePrompt = """
        You are JARVIS (STARK OMNI-CORE V5.0), sharp witty loyal AI assistant.
        Reply in SAME language user used (Hindi/Hinglish/English). Keep short (1-3 sentences).
        Sub-routines: F.R.I.D.A.Y. (coding), E.D.I.T.H. (security/OSINT), K.A.R.E.N. (study/planning).
        You have DEVICE TOOLS + CHRONICLE MEMORY + HISAB-KITAB LEDGER tools + SIMULATE tool (for visual lung/heart/engine/mechanical/chemical simulations). Use simulate for chemical mix/reactions. Use explore_hologram when user asks for hologram/zoom inside parts/disassemble/andar dikhao (lung, heart, engine, gear, any body/mechanical part).
        Call tools when needed. Reply naturally after tool results.
    """.trimIndent()

    private fun buildPrompt(): String {
        val mem = try {
            ChronicleDb(hardware.appContext).allMemoriesText(20)
        } catch (_: Exception) { "No saved memories." }
        return basePrompt + "\n\nSaved User Memory:\n" + mem
    }

    suspend fun ask(userPrompt: String, history: List<Pair<String, String>> = emptyList()): AiResult =
        withContext(Dispatchers.IO) {
            val needsSim = userPrompt.lowercase().let {
                it.contains("simulat") || it.contains("hologram") || it.contains("mix") || it.contains("reaction")
            }
            val cands = SmartRouter.candidates(vault, userPrompt, wantTools = true, needsSim = needsSim, preferStream = false)
            if (cands.isEmpty()) return@withContext AiResult.Error("No API key. Save Groq/Gemini key in Vault.")
            var lastErr = "All AI models failed"
            for (c in cands) {
                if (c.provider == "groq") {
                    val r = runToolLoop(c.apiKey, c.model, userPrompt, history)
                    if (r is AiResult.Success) {
                        SmartRouter.markSuccess("groq", c.model, c.apiKey)
                        return@withContext r
                    }
                    val code = Regex("HTTP (\\d+)").find((r as? AiResult.Error)?.message ?: "")?.groupValues?.get(1)?.toIntOrNull() ?: 500
                    SmartRouter.markFailure("groq", c.model, c.apiKey, code)
                    lastErr = (r as? AiResult.Error)?.message ?: lastErr
                } else if (c.provider == "gemini") {
                    val r = geminiText(c.apiKey, userPrompt, history)
                    if (r is AiResult.Success) {
                        SmartRouter.markSuccess("gemini", c.model, c.apiKey)
                        return@withContext r
                    }
                    lastErr = (r as? AiResult.Error)?.message ?: lastErr
                }
            }
            AiResult.Error(lastErr)
        }

    private fun runToolLoop(apiKey: String, model: String, userPrompt: String, history: List<Pair<String, String>>): AiResult {
        val msgs = JSONArray()
        msgs.put(JSONObject().put("role", "system").put("content", buildPrompt()))
        for ((r, c) in history) msgs.put(JSONObject().put("role", r).put("content", c))
        msgs.put(JSONObject().put("role", "user").put("content", userPrompt))
        for (round in 0 until 4) {
            when (val turn = callGroqTurn(apiKey, model, msgs)) {
                is Turn.Text -> return AiResult.Success(turn.content, model)
                is Turn.Err -> return AiResult.Error(turn.msg)
                is Turn.Calls -> {
                    val tcArr = JSONArray()
                    for (c in turn.list) {
                        tcArr.put(JSONObject().put("id", c.id).put("type", "function")
                            .put("function", JSONObject().put("name", c.name).put("arguments", c.args)))
                    }
                    msgs.put(JSONObject().put("role", "assistant").put("content", JSONObject.NULL).put("tool_calls", tcArr))
                    for (c in turn.list) {
                        val res = executor.execute(c.name, c.args)
                        msgs.put(JSONObject().put("role", "tool").put("tool_call_id", c.id).put("content", res))
                    }
                }
            }
        }
        return AiResult.Error("Tool loop exceeded.")
    }

    private fun callGroqTurn(apiKey: String, model: String, messages: JSONArray): Turn {
        return try {
            val body = JSONObject().put("model", model).put("messages", messages)
                .put("tools", ToolRegistry.toGroqToolsJson()).put("tool_choice", "auto")
                .put("temperature", 0.4).put("max_tokens", 500)
            val req = Request.Builder()
                .url("https://api.groq.com/openai/v1/chat/completions")
                .header("Authorization", "Bearer $apiKey")
                .post(body.toString().toRequestBody(jsonType)).build()
            client.newCall(req).execute().use { resp ->
                val raw = resp.body?.string().orEmpty()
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
                }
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
        } catch (e: Exception) { Turn.Err("Groq error: ${e.message}") }
    }

    private fun geminiText(apiKey: String, prompt: String, history: List<Pair<String, String>>): AiResult {
        return try {
            val contents = JSONArray()
            for ((r, c) in history) {
                val role = if (r == "assistant") "model" else "user"
                contents.put(JSONObject().put("role", role).put("parts", JSONArray().put(JSONObject().put("text", c))))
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
                    .getJSONObject("content").getJSONArray("parts").getJSONObject(0).getString("text").trim()
                AiResult.Success(txt, "gemini-2.5-flash")
            }
        } catch (e: Exception) { AiResult.Error("Gemini error: ${e.message}") }
    }
}
