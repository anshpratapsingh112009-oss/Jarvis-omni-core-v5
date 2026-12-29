package com.smilespreader05.jarvis

import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONArray
import org.json.JSONObject
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicInteger

object SmartRouter {
    data class Candidate(
        val provider: String,
        val model: String,
        val apiKey: String,
        val useTools: Boolean,
        val stream: Boolean
    )

    private val cooldownUntil = ConcurrentHashMap<String, Long>()
    private val modelCache = ConcurrentHashMap<String, List<String>>()
    private val geminiModelCache = ConcurrentHashMap<String, List<String>>()
    private val rr = AtomicInteger(0)
    private val client = OkHttpClient.Builder()
        .connectTimeout(12, TimeUnit.SECONDS)
        .readTimeout(65, TimeUnit.SECONDS).build()
    private val jsonType = "application/json; charset=utf-8".toMediaType()

    private fun keyId(p: String, m: String, k: String): String =
        "$p|$m|${k.takeLast(6)}|${k.hashCode()}"

    fun isHealthy(p: String, m: String, k: String): Boolean =
        (cooldownUntil[keyId(p, m, k)] ?: 0L) <= System.currentTimeMillis()

    fun markFailure(p: String, m: String, k: String, code: Int) {
        val ms = when (code) {
            401, 403, 404 -> 20 * 60_000L
            429 -> 90_000L
            400 -> 45_000L
            else -> 30_000L
        }
        cooldownUntil[keyId(p, m, k)] = System.currentTimeMillis() + ms
    }

    fun markSuccess(p: String, m: String, k: String) {
        cooldownUntil.remove(keyId(p, m, k))
    }

    private fun isComplex(prompt: String, needsSim: Boolean): Boolean {
        if (needsSim) return true
        if (prompt.length > 140) return true
        val low = prompt.lowercase()
        val keys = listOf(
            "code", "debug", "kotlin", "python", "java", "html", "javascript", "css",
            "simulat", "hologram", "explain", "why", "how", "derive", "calculate",
            "chemical", "reaction", "mechanism", "anatomy", "algorithm", "physics"
        )
        return keys.any { low.contains(it) }
    }

    private fun fetchAvailableGroqModels(apiKey: String): List<String> {
        val id = apiKey.hashCode().toString() + apiKey.takeLast(4)
        modelCache[id]?.let { return it }
        return try {
            val req = Request.Builder()
                .url("https://api.groq.com/openai/v1/models")
                .header("Authorization", "Bearer $apiKey")
                .build()
            client.newCall(req).execute().use { resp ->
                if (!resp.isSuccessful) return emptyList()
                val raw = resp.body?.string().orEmpty()
                val arr = JSONObject(raw).optJSONArray("data") ?: return emptyList()
                val list = mutableListOf<String>()
                for (i in 0 until arr.length()) {
                    val m = arr.getJSONObject(i).optString("id", "")
                    if (m.isNotBlank()) list.add(m)
                }
                if (list.isNotEmpty()) modelCache[id] = list
                list
            }
        } catch (_: Exception) { emptyList() }
    }

    private fun pickModels(apiKey: String, complex: Boolean): List<String> {
        val preferred = if (complex) listOf(
            "openai/gpt-oss-120b",
            "openai/gpt-oss-20b",
            "qwen/qwen3-32b",
            "qwen/qwen3-27b",
            "qwen/qwen3.6-27b",
            "deepseek-r1-distill-llama-70b",
            "llama-3.3-70b-versatile",
            "llama3-70b-8192",
            "mixtral-8x7b-32768"
        ) else listOf(
            "openai/gpt-oss-20b",
            "openai/gpt-oss-120b",
            "llama-3.1-8b-instant",
            "gemma2-9b-it",
            "llama3-8b-8192",
            "qwen/qwen3-32b"
        )
        val avail = fetchAvailableGroqModels(apiKey)
        if (avail.isNotEmpty()) {
            val availSet = avail.toSet()
            val picked = preferred.filter { it in availSet }.toMutableList()
            for (m in avail) {
                if (picked.size >= 4) break
                if (m !in picked && !m.contains("whisper") && !m.contains("tts")) picked.add(m)
            }
            if (picked.isNotEmpty()) return picked.take(4)
        }
        return preferred.take(4)
    }

    fun candidates(
        vault: VaultManager,
        prompt: String,
        wantTools: Boolean,
        needsSim: Boolean,
        preferStream: Boolean
    ): List<Candidate> {
        val groqKeys = vault.getGroqKeys()
        val gemKeys = vault.getGeminiKeys()
        val complex = isComplex(prompt, needsSim)
        val order = mutableListOf<Candidate>()
        if (groqKeys.isNotEmpty()) {
            val start = if (groqKeys.size > 1) rr.getAndIncrement() % groqKeys.size else 0
            for (i in groqKeys.indices) {
                val k = groqKeys[(start + i) % groqKeys.size]
                val models = pickModels(k, complex)
                for (m in models) order.add(Candidate("groq", m, k, wantTools, preferStream))
            }
        }
        if (gemKeys.isNotEmpty()) {
            val start = if (gemKeys.size > 1) rr.getAndIncrement() % gemKeys.size else 0
            for (i in gemKeys.indices) {
                val k = gemKeys[(start + i) % gemKeys.size]
                order.add(Candidate("gemini", "gemini-2.5-flash", k, false, false))
            }
        }
        val healthy = order.filter { isHealthy(it.provider, it.model, it.apiKey) }
        return if (healthy.isNotEmpty()) healthy + order.filterNot { it in healthy } else order
    }

    fun completeRaw(
        vault: VaultManager,
        systemPrompt: String,
        userPrompt: String,
        maxTokens: Int = 1800,
        preferModel: String? = null
    ): String {
        val list = candidates(vault, userPrompt, wantTools = false, needsSim = true, preferStream = false)
            .let { cs ->
                if (preferModel != null) cs.sortedBy { if (it.model == preferModel) 0 else 1 } else cs
            }
        if (list.isEmpty()) throw RuntimeException("No API key in Vault")
        var lastErr = "All AI keys failed"
        for (c in list) {
            try {
                val text = when (c.provider) {
                    "groq" -> callGroqRaw(c.apiKey, c.model, systemPrompt, userPrompt, maxTokens)
                    "gemini" -> callGeminiText(c.apiKey, systemPrompt, userPrompt)
                    else -> ""
                }
                if (text.isNotBlank()) {
                    markSuccess(c.provider, c.model, c.apiKey)
                    return text
                }
            } catch (e: Exception) {
                val msg = e.message ?: "Network error"
                val code = Regex("HTTP (\\d+)").find(msg)?.groupValues?.get(1)?.toIntOrNull() ?: 500
                markFailure(c.provider, c.model, c.apiKey, code)
                lastErr = msg
            }
        }
        throw RuntimeException(lastErr)
    }

    private fun callGroqRaw(
        apiKey: String,
        model: String,
        systemPrompt: String,
        userPrompt: String,
        maxTokens: Int
    ): String {
        val body = JSONObject()
            .put("model", model)
            .put("temperature", 0.25)
            .put("max_tokens", maxTokens)
            .put("messages", JSONArray()
                .put(JSONObject().put("role", "system").put("content", systemPrompt))
                .put(JSONObject().put("role", "user").put("content", userPrompt))
            )
        val req = Request.Builder()
            .url("https://api.groq.com/openai/v1/chat/completions")
            .header("Authorization", "Bearer $apiKey")
            .post(body.toString().toRequestBody(jsonType)).build()
        client.newCall(req).execute().use { resp ->
            val raw = resp.body?.string().orEmpty()
            if (!resp.isSuccessful) throw RuntimeException("Groq HTTP ${resp.code}: ${raw.take(160)}")
            val choices = JSONObject(raw).optJSONArray("choices") ?: throw RuntimeException("No choices")
            if (choices.length() == 0) throw RuntimeException("Empty choices")
            return choices.getJSONObject(0).getJSONObject("message").optString("content", "").trim()
        }
    }

    fun callGeminiChat(
        apiKey: String,
        systemPrompt: String,
        history: List<Pair<String, String>>,
        prompt: String
    ): String {
        val models = pickGeminiModels(apiKey)
        var lastErr = "Gemini failed"
        for (m in models) {
            try {
                val text = callGeminiRawWithModel(apiKey, m, systemPrompt, history, prompt)
                if (text.isNotBlank()) {
                    markSuccess("gemini", m, apiKey)
                    return text
                }
            } catch (e: Exception) {
                val msg = e.message ?: "Gemini error"
                val code = Regex("HTTP (\\d+)").find(msg)?.groupValues?.get(1)?.toIntOrNull() ?: 500
                markFailure("gemini", m, apiKey, code)
                lastErr = msg
                if (code == 401 || code == 403) break
            }
        }
        throw RuntimeException(lastErr)
    }

    fun callGeminiText(apiKey: String, systemPrompt: String, userPrompt: String): String =
        callGeminiChat(apiKey, systemPrompt, emptyList(), userPrompt)

    private fun callGeminiRawWithModel(
        apiKey: String,
        model: String,
        systemPrompt: String,
        history: List<Pair<String, String>>,
        prompt: String
    ): String {
        val contents = JSONArray()
        for ((r, c) in history) {
            val role = if (r == "assistant") "model" else "user"
            contents.put(JSONObject().put("role", role)
                .put("parts", JSONArray().put(JSONObject().put("text", c))))
        }
        contents.put(JSONObject().put("role", "user")
            .put("parts", JSONArray().put(JSONObject().put("text", prompt))))
        val body = JSONObject()
            .put("system_instruction", JSONObject().put("parts", JSONArray().put(JSONObject().put("text", systemPrompt))))
            .put("contents", contents)
        val url = "https://generativelanguage.googleapis.com/v1beta/models/$model:generateContent?key=$apiKey"
        val req = Request.Builder().url(url).post(body.toString().toRequestBody(jsonType)).build()
        client.newCall(req).execute().use { resp ->
            val raw = resp.body?.string().orEmpty()
            if (!resp.isSuccessful) throw RuntimeException("Gemini HTTP ${resp.code}: ${raw.take(160)}")
            return JSONObject(raw).getJSONArray("candidates").getJSONObject(0)
                .getJSONObject("content").getJSONArray("parts").getJSONObject(0)
                .optString("text", "").trim()
        }
    }
}
