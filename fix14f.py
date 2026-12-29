content = r'''package com.smilespreader05.jarvis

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
        Keep replies SHORT and conversational (1-3 sentences) — live voice call.
        Sub-routines: F.R.I.D.A.Y. (coding), E.D.I.T.H. (security/OSINT), K.A.R.E.N. (study/planning).
        You have DEVICE TOOLS + CHRONICLE MEMORY + HISAB-KITAB LEDGER + SIMULATE/HOLOGRAM tools.
        Use tools automatically for device actions, memory, ledger, or visual simulators.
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
        val cands = SmartRouter.candidates(
            vault, prompt, wantTools = true, needsSim = false, preferStream = true
        )
        if (cands.isEmpty()) return@withContext NeuralBrain.AiResult.Error("No API key in Vault.")
        var lastErr = "Stream failed"

        for (cand in cands) {
            if (cand.provider == "groq") {
                try {
                    val messages = JSONArray()
                    messages.put(JSONObject().put("role", "system").put("content", buildPrompt()))
                    for ((r, c) in history) messages.put(JSONObject().put("role", r).put("content", c))
                    messages.put(JSONObject().put("role", "user").put("content", prompt))
                    for (round in 0 until 3) {
                        val outcome = try {
                            streamer.streamChat(cand.apiKey, cand.model, messages, ToolRegistry.toGroqToolsJson()) { s ->
                                onSentence(s)
                            }
                        } catch (e: Exception) {
                            val code = Regex("HTTP (\\d+)").find(e.message ?: "")?.groupValues?.get(1)?.toIntOrNull() ?: 500
                            if (code == 400) {
                                streamer.streamChat(cand.apiKey, cand.model, messages, null) { s -> onSentence(s) }
                            } else throw e
                        }
                        if (outcome.toolCalls.isEmpty()) {
                            if (outcome.text.isBlank()) throw RuntimeException("Empty reply")
                            SmartRouter.markSuccess("groq", cand.model, cand.apiKey)
                            return@withContext NeuralBrain.AiResult.Success(outcome.text, cand.model)
                        }
                        val tcArr = JSONArray()
                        for (c in outcome.toolCalls) {
                            tcArr.put(JSONObject().put("id", c.id).put("type", "function")
                                .put("function", JSONObject().put("name", c.name).put("arguments", c.args)))
                        }
                        messages.put(JSONObject().put("role", "assistant")
                            .put("content", JSONObject.NULL).put("tool_calls", tcArr))
                        for (c in outcome.toolCalls) {
                            val res = executor.execute(c.name, c.args)
                            messages.put(JSONObject().put("role", "tool")
                                .put("tool_call_id", c.id).put("content", res))
                        }
                    }
                    throw RuntimeException("Tool loop exceeded")
                } catch (e: Exception) {
                    val code = Regex("HTTP (\\d+)").find(e.message ?: "")?.groupValues?.get(1)?.toIntOrNull() ?: 500
                    SmartRouter.markFailure("groq", cand.model, cand.apiKey, code)
                    lastErr = e.message ?: lastErr
                }
            } else if (cand.provider == "gemini") {
                try {
                    val text = SmartRouter.callGeminiChat(cand.apiKey, buildPrompt(), history, prompt)
                    val sentences = text.split(Regex("(?<=[.!?।])\\s+")).map { it.trim() }.filter { it.isNotEmpty() }
                    if (sentences.isEmpty()) onSentence(text) else sentences.forEach { onSentence(it) }
                    return@withContext NeuralBrain.AiResult.Success(text, cand.model)
                } catch (e: Exception) {
                    lastErr = e.message ?: lastErr
                }
            }
        }
        NeuralBrain.AiResult.Error(lastErr)
    }
}
'''
open("app/src/main/java/com/smilespreader05/jarvis/NeuralStreamer.kt", "w", encoding="utf-8").write(content)
print("wrote clean NeuralStreamer.kt")
