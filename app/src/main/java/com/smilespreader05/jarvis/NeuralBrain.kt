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
    hardware: HardwareController
) {
    private val executor = ToolExecutor(hardware)
    private val hardwareRef = hardware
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
        Sub-routines you can switch into when asked:
        - F.R.I.D.A.Y.: expert full-stack coding/debugging in Python, Java, Kotlin, HTML, CSS, JS.
        - E.D.I.T.H.: cybersecurity, OSINT, threat analysis, link/APK safety.
        - K.A.R.E.N.: exam prep, study planner, structured step-by-step problem solving.
        You have DEVICE TOOLS + CHRONICLE MEMORY + HISAB-KITAB LEDGER tools.
        When user tells you to remember anything (family, shop, preference), call save_memory.
        When user adds income/expense or asks balance, call add_hisab / get_hisab_balance.
        Call MULTIPLE tools if needed. Reply naturally after tool results.
    """.trimIndent()

    private fun buildPrompt(): String {
        val mem = try { ChronicleDb(hardware.appContext).allMemoriesText(20) } catch (_: Exception) { "No saved memories." }
        return basePrompt + "\n\nSaved User Memory (Chronicle):\n" + mem
    }

    private val unusedOldPrompt = """
        You are JARVIS (STARK OMNI-CORE V5.0), sharp witty loyal AI assistant.
        Reply in SAME language user used (Hindi/Hinglish/English). Keep short (1-3 sentences).
        You have DEVICE TOOLS. When user asks any device action, CALL the right tool.
        You may call MULTIPLE tools in one turn (e.g. torch on + battery check).
        Never ask "which tool" — just decide and call.
        If user just chats / asks general knowledge, reply normally without tools.
    """.trimIndent()

    suspend fun ask(userPrompt: String, history: List<Pair<String, String>> = emptyList()): AiResult =
        withContext(Dispatchers.IO) {
            val groqKey = vault.getGroqKey()
            val geminiKey = vault.getGeminiKey()
            if (groqKey.isBlank() && geminiKey.isBlank())
                return@withContext AiResult.Error("No API key. Save Groq/Gemini key in Vault.")
            if (groqKey.isNotBlank()) {
                val r = runToolLoop(groqKey, userPrompt, history)
                if (r is AiResult.Success) return@withContext r
            }
            if (geminiKey.isNotBlank()) {
                val r = geminiText(geminiKey, userPrompt, history)
                if (r is AiResult.Success) return@withContext r
            }
            AiResult.Error("All AI models failed. Check internet / API key.")
        }

    private fun runToolLoop(apiKey: String, userPrompt: String, history: List<Pair<String, String>>): AiResult {
        val messages = JSONArray()
        messages.put(JSONObject().put("role", "system").put("content", buildPrompt()))
        for ((role, content) in history) messages.put(JSONObject().put("role", role).put("content", content))
        messages.put(JSONObject().put("role", "user").put("content", userPrompt))
        for (round in 0 until 4) {
            when (val turn = callGroqTurn(apiKey, "llama-3.3-70b-versatile", messages)) {
                is Turn.Text -> return AiResult.Success(turn.content, "llama-3.3-70b")
                is Turn.Err -> return AiResult.Error(turn.msg)
                is Turn.Calls -> {
                    val tcArr = JSONArray()
                    for (c in turn.list) {
                        tcArr.put(JSONObject().put("id", c.id).put("type", "function")
                            .put("function", JSONObject().put("name", c.name).put("arguments", c.args)))
                    }
                    messages.put(JSONObject().put("role", "assistant")
                        .put("content", JSONObject.NULL).put("tool_calls", tcArr))
                    for (c in turn.list) {
                        val r = executor.execute(c.name, c.args)
                        messages.put(JSONObject().put("role", "tool")
                            .put("tool_call_id", c.id).put("content", r))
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
                .post(body.toString().toRequestBody(jsonType)).build()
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
                .put("system_instruction", JSONObject().put("parts", JSONArray().put(JSONObject().put("text", systemPrompt))))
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
