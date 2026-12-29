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
        You have DEVICE TOOLS + CHRONICLE MEMORY + HISAB-KITAB LEDGER + SIMULATE + EXPLORE_HOLOGRAM tools.
        Use simulate for chemical mixing/reactions/physics. Use explore_hologram for zoom-inside human body/mechanical parts holograms.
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
            val cands = SmartRouter.candidates(
                vault, userPrompt, wantTools = true, needsSim = needsSim, preferStream = false
            )
            if (cands.isEmpty()) return@withContext AiResult.Error("No API key. Save key in Vault.")
            var lastErr = "All AI models failed"
            for (c in cands) {
                if (c.provider == "groq") {
                    val r = runToolLoop(c.apiKey, c.model, userPrompt, history)
                    if (r is AiResult.Success) {
                        SmartRouter.markSuccess("groq", c.model, c.apiKey)
                        return@withContext r
                    }
                    val code = Regex("HTTP (\\d+)").find((r as? AiResult.Error)?.message ?: "")
                        ?.groupValues?.get(1)?.toIntOrNull() ?: 500
                    SmartRouter.markFailure("groq", c.model, c.apiKey, code)
                    lastErr = (r as? AiResult.Error)?.message ?: lastErr
                } else if (c.provider == "gemini") {
                    val r = geminiText(c.apiKey, userPrompt, history)
                    if (r is AiResult.Success) return@withContext r
                    lastErr = (r as? AiResult.Error)?.message ?: lastErr
                }
            }
            AiResult.Error(lastErr)
        }
'''
open("app/src/main/java/com/smilespreader05/jarvis/NeuralBrain.kt", "w", encoding="utf-8").write(content)
print("wrote NeuralBrain.kt part 1")
