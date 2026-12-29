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
    private val rr = AtomicInteger(0)
    private val client = OkHttpClient.Builder()
        .connectTimeout(15, TimeUnit.SECONDS)
        .readTimeout(65, TimeUnit.SECONDS)
        .build()
    private val jsonType = "application/json; charset=utf-8".toMediaType()

    private fun keyId(p: String, m: String, k: String): String =
        "$p|$m|${k.takeLast(6)}|${k.hashCode()}"

    fun isHealthy(p: String, m: String, k: String): Boolean =
        (cooldownUntil[keyId(p, m, k)] ?: 0L) <= System.currentTimeMillis()

    fun markFailure(p: String, m: String, k: String, code: Int) {
        val ms = when (code) {
            401, 403 -> 30 * 60_000L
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
        val low = prompt.lowercase()
        if (prompt.length > 160) return true
        val keys = listOf(
            "code", "debug", "kotlin", "python", "java", "html", "javascript", "css",
            "simulate", "simulator", "hologram", "explain", "why", "how", "derive",
            "calculate", "chemical", "reaction", "mechanism", "anatomy", "algorithm"
        )
        return keys.any { low.contains(it) }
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
        fun addGroq(model: String, tools: Boolean) {
            if (groqKeys.isEmpty()) return
            val start = if (groqKeys.size > 1) rr.getAndIncrement() % groqKeys.size else 0
            for (i in groqKeys.indices) {
                val k = groqKeys[(start + i) % groqKeys.size]
                order.add(Candidate("groq", model, k, tools, preferStream))
            }
        }
        fun addGem() {
            if (gemKeys.isEmpty()) return
            val start = if (gemKeys.size > 1) rr.getAndIncrement() % gemKeys.size else 0
            for (i in gemKeys.indices) {
                val k = gemKeys[(start + i) % gemKeys.size]
                order.add(Candidate("gemini", "gemini-2.5-flash", k, false, false))
            }
        }

        if (complex) {
            addGroq("llama-3.3-70b-versatile", wantTools)
            addGroq("llama-3.1-8b-instant", wantTools)
            addGem()
        } else {
            addGroq("llama-3.1-8b-instant", wantTools)
            addGroq("llama-3.3-70b-versatile", wantTools)
            addGem()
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
        var lastErr = "All keys failed"
        for (c in list) {
            try {
                val pair = when (c.provider) {
                    "groq" -> callGroqRaw(c.apiKey, c.model, systemPrompt, userPrompt, maxTokens)
                    "gemini" -> callGeminiRaw(c.apiKey, systemPrompt, userPrompt)
                    else -> false to "Unknown provider"
                }
                if (pair.first && pair.second.isNotBlank()) {
                    markSuccess(c.provider, c.model, c.apiKey)
                    return pair.second
                }
                val code = Regex("HTTP (\\d+)").find(pair.second)?.groupValues?.get(1)?.toIntOrNull() ?: 400
                markFailure(c.provider, c.model, c.apiKey, code)
                lastErr = pair.second.ifBlank { "Empty response" }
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
    ): Pair<Boolean, String> {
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
            .post(body.toString().toRequestBody(jsonType))
            .build()
        client.newCall(req).execute().use { resp ->
            val raw = resp.body?.string().orEmpty()
            if (!resp.isSuccessful) return false to "Groq HTTP ${resp.code}: ${raw.take(120)}"
            val txt = JSONObject(raw)
                .getJSONArray("choices").getJSONObject(0)
                .getJSONObject("message").optString("content", "")
                .trim()
            return true to txt
        }
    }

    private fun callGeminiRaw(
        apiKey: String,
        systemPrompt: String,
        userPrompt: String
    ): Pair<Boolean, String> {
        val body = JSONObject()
            .put("system_instruction", JSONObject().put("parts", JSONArray().put(JSONObject().put("text", systemPrompt))))
            .put("contents", JSONArray()
                .put(JSONObject().put("role", "user")
                    .put("parts", JSONArray().put(JSONObject().put("text", userPrompt))))
            )
        val url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=$apiKey"
        val req = Request.Builder().url(url).post(body.toString().toRequestBody(jsonType)).build()
        client.newCall(req).execute().use { resp ->
            val raw = resp.body?.string().orEmpty()
            if (!resp.isSuccessful) return false to "Gemini HTTP ${resp.code}: ${raw.take(120)}"
            val txt = JSONObject(raw)
                .getJSONArray("candidates").getJSONObject(0)
                .getJSONObject("content")
                .getJSONArray("parts").getJSONObject(0)
                .optString("text", "").trim()
            return true to txt
        }
    }
}
