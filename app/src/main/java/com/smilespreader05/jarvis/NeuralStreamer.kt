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
        Sub-routines: F.R.I.D.A.Y. (coding), E.D.I.T.H. (cybersecurity/OSINT), K.A.R.E.N. (study/strategy).
        You have DEVICE TOOLS + CHRONICLE MEMORY (save_memory, recall_memory, forget_memory) + HISAB-KITAB (add_hisab, get_hisab_balance, export_backup).
        Use tools automatically for device actions, memory, or ledger.
        After tools run, give a short spoken confirmation.
    """.trimIndent()

    private fun buildPrompt(): String {
        val mem = try { ChronicleDb(executorContext()).allMemoriesText(20) } catch (_: Exception) { "No saved memories." }
        return systemPrompt + "\n\nSaved User Memory (Chronicle):\n" + mem
    }

    private fun executorContext(): android.content.Context {
        return try {
            val f = executor.javaClass.getDeclaredField("chronicle")
            f.isAccessible = true
            val cdb = f.get(executor)
            val cf = cdb.javaClass.getDeclaredField("context")
            cf.isAccessible = true
            cf.get(cdb) as android.content.Context
        } catch (_: Exception) {
            val f = executor.javaClass.getDeclaredField("hardware")
            f.isAccessible = true
            val hw = f.get(executor)
            val c = hw.javaClass.getDeclaredField("context")
            c.isAccessible = true
            c.get(hw) as android.content.Context
        }
    }

    private val oldPrompt = """
        You are JARVIS (STARK OMNI-CORE V5.0), sharp, witty, loyal AI assistant.
        Reply in the SAME language the user used (Hindi/Hinglish/English).
        Keep replies SHORT and conversational (1-3 sentences) — this is a live voice call.
        You have DEVICE TOOLS. Call the right tool for any device action (torch, battery, time, app, url, clipboard, maps, ram).
        You may call MULTIPLE tools at once. Never ask "which tool" — just act.
        After tools run, give a short spoken confirmation.
    """.trimIndent()

    suspend fun askStream(
        prompt: String,
        history: List<Pair<String, String>>,
        onSentence: (String) -> Unit
    ): NeuralBrain.AiResult = withContext(Dispatchers.IO) {
        val apiKey = vault.getGroqKey()
        if (apiKey.isBlank()) return@withContext NeuralBrain.AiResult.Error("Groq key missing")
        val messages = JSONArray()
        messages.put(JSONObject().put("role", "system").put("content", buildPrompt()))
        for ((role, content) in history) messages.put(JSONObject().put("role", role).put("content", content))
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
            NeuralBrain.AiResult.Error("Stream error: ${e.message}")
        }
    }
}
