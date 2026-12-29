content = r'''package com.smilespreader05.jarvis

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
        .readTimeout(60, TimeUnit.SECONDS)
        .build()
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
        - E.D.I.T.H.: cybersecurity, OSINT, threat analysis, URL/APK safety.
        - K.A.R.E.N.: exam prep, study planner, structured step-by-step problem solving.
        You have DEVICE TOOLS + CHRONICLE MEMORY + HISAB-KITAB LEDGER tools.
        When user tells you to remember anything (family, shop, preference), call save_memory.
        When user adds income/expense or asks balance, call add_hisab / get_hisab_balance.
        Call MULTIPLE tools in one turn if needed. Reply naturally after tool results.
    """.trimIndent()

    private fun buildPrompt(): String {
        val mem = try {
            ChronicleDb(hardware.appContext).allMemoriesText(20)
        } catch (_: Exception) {
            "No saved memories."
        }
        return basePrompt + "\n\nSaved User Memory (Chronicle):\n" + mem
    }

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
'''
with open("app/src/main/java/com/smilespreader05/jarvis/NeuralBrain.kt", "w", encoding="utf-8") as f:
    f.write(content)
print("wrote NeuralBrain.kt part 1")
