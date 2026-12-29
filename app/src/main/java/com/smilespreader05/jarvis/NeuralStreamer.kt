package com.smilespreader05.jarvis

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONArray
import org.json.JSONObject

class NeuralStreamer(
    private val vault: VaultManager,
    private val executor: ToolExecutor
) {
    private val streamer = GroqStreamer()

    private val systemPrompt = """
        You are JARVIS (STARK OMNI-CORE V5.0), sharp, witty, loyal AI assistant.
        Reply in the SAME language the user used (Hindi/Hinglish/English).
        Keep replies SHORT (1-3 sentences) — live voice call.
        Sub-routines: F.R.I.D.A.Y. (coding), E.D.I.T.H. (security/OSINT), K.A.R.E.N. (study/planning).
        You have DEVICE TOOLS + CHRONICLE MEMORY + HISAB-KITAB LEDGER tools.
        Use tools automatically for device actions, memory, or ledger.
    """.trimIndent()

    private fun buildPrompt(): String {
        val mem = try {
            ChronicleDb(executor.memoryContext()).allMemoriesText(20)
        } catch (_: Exception) { "No saved memories." }
        return systemPrompt + "\n\nSaved User Memory:\n" + mem
    }

    suspend fun askStream(
        prompt: String,
        history: List<Pair<String, String>>,
        onSentence: (String) -> Unit
    ): NeuralBrain.AiResult = withContext(Dispatchers.IO) {
        val candidates = SmartRouter.candidates(vault, prompt, wantTools = true, needsSim = false, preferStream = true)
            .filter { it.provider == "groq" }
        if (candidates.isEmpty()) return@withContext NeuralBrain.AiResult.Error("No Groq API key. Add key in Vault.")
        val messages = JSONArray()
        messages.put(JSONObject().put("role", "system").put("content", buildPrompt()))
        for ((role, content) in history) {
            messages.put(JSONObject().put("role", role).put("content", content))
        }
        messages.put(JSONObject().put("role", "user").put("content", prompt))
        var lastErr = "Stream failed"
        for (cand in candidates) {
            val apiKey = cand.apiKey
            val model = cand.model
            try {
            for (round in 0 until 3) {
                val outcome = try {
                    streamer.streamChat(apiKey, model, messages, ToolRegistry.toGroqToolsJson()) { sentence ->
                        onSentence(sentence)
                    }
                } catch (e: Exception) {
                    val code = Regex("HTTP (\\d+)").find(e.message ?: "")?.groupValues?.get(1)?.toIntOrNull() ?: 400
                    SmartRouter.markFailure("groq", model, apiKey, code)
                    throw e
                }
                if (outcome.toolCalls.isEmpty()) {
                    if (outcome.text.isBlank()) return@withContext NeuralBrain.AiResult.Error("Empty reply")
                    return@withContext NeuralBrain.AiResult.Success(outcome.text, model)
                }
                val tcArr = JSONArray()
                for (c in outcome.toolCalls) {
                    tcArr.put(JSONObject().put("id", c.id).put("type", "function")
                        .put("function", JSONObject().put("name", c.name).put("arguments", c.args)))
                }
                messages.put(JSONObject().put("role", "assistant")
                    .put("content", JSONObject.NULL).put("tool_calls", tcArr))
                for (c in outcome.toolCalls) {
                    val result = executor.execute(c.name, c.args)
                    messages.put(JSONObject().put("role", "tool")
                        .put("tool_call_id", c.id).put("content", result))
                }
            }
            NeuralBrain.AiResult.Error("Tool loop exceeded")
            } catch (e: Exception) {
                lastErr = e.message ?: "Stream error"
            }
        }
        NeuralBrain.AiResult.Error(lastErr)
    }
}
