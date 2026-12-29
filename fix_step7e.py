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
        Keep replies SHORT and conversational (1-3 sentences) — this is a live voice call.
        Sub-routines you can switch into when asked:
        - F.R.I.D.A.Y.: expert full-stack coding/debugging in Python, Java, Kotlin, HTML, CSS, JS.
        - E.D.I.T.H.: cybersecurity, OSINT, threat analysis, URL/APK safety.
        - K.A.R.E.N.: exam prep, study planner, structured step-by-step solving.
        You have DEVICE TOOLS + CHRONICLE MEMORY + HISAB-KITAB LEDGER tools.
        Use tools automatically for device actions, memory, or ledger.
        After tools run, give a short spoken confirmation.
    """.trimIndent()

    private fun buildPrompt(): String {
        val mem = try {
            ChronicleDb(executor.memoryContext()).allMemoriesText(20)
        } catch (_: Exception) {
            "No saved memories."
        }
        return systemPrompt + "\n\nSaved User Memory (Chronicle):\n" + mem
    }

    suspend fun askStream(
        prompt: String,
        history: List<Pair<String, String>>,
        onSentence: (String) -> Unit
    ): NeuralBrain.AiResult = withContext(Dispatchers.IO) {
        val apiKey = vault.getGroqKey()
        if (apiKey.isBlank()) return@withContext NeuralBrain.AiResult.Error("Groq key missing")
        val messages = JSONArray()
        messages.put(JSONObject().put("role", "system").put("content", buildPrompt()))
        for ((role, content) in history) {
            messages.put(JSONObject().put("role", role).put("content", content))
        }
        messages.put(JSONObject().put("role", "user").put("content", prompt))
        val model = "llama-3.1-8b-instant"
        try {
            for (round in 0 until 3) {
                val outcome = streamer.streamChat(apiKey, model, messages, ToolRegistry.toGroqToolsJson()) { sentence ->
                    onSentence(sentence)
                }
                if (outcome.toolCalls.isEmpty()) {
                    if (outcome.text.isBlank()) return@withContext NeuralBrain.AiResult.Error("Empty reply")
                    return@withContext NeuralBrain.AiResult.Success(outcome.text, model)
                }
                val tcArr = JSONArray()
                for (c in outcome.toolCalls) {
                    tcArr.put(
                        JSONObject().put("id", c.id).put("type", "function")
                            .put("function", JSONObject().put("name", c.name).put("arguments", c.args))
                    )
                }
                messages.put(
                    JSONObject().put("role", "assistant")
                        .put("content", JSONObject.NULL).put("tool_calls", tcArr)
                )
                for (c in outcome.toolCalls) {
                    val result = executor.execute(c.name, c.args)
                    messages.put(
                        JSONObject().put("role", "tool")
                            .put("tool_call_id", c.id).put("content", result)
                    )
                }
            }
            NeuralBrain.AiResult.Error("Tool loop exceeded")
        } catch (e: Exception) {
            NeuralBrain.AiResult.Error("Stream error: ${e.message}")
        }
    }
}
'''
with open("app/src/main/java/com/smilespreader05/jarvis/NeuralStreamer.kt", "w", encoding="utf-8") as f:
    f.write(content)
print("wrote clean NeuralStreamer.kt")
