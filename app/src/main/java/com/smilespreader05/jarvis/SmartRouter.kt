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
    private val groqCache = ConcurrentHashMap<String, List<String>>()
    private val geminiCache = ConcurrentHashMap<String, List<String>>()
    private val rr = AtomicInteger(0)

    private val client = OkHttpClient.Builder()
        .connectTimeout(12, TimeUnit.SECONDS)
        .readTimeout(65, TimeUnit.SECONDS)
        .build()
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

    private fun fetchGroqModels(apiKey: String): List<String> {
        val cid = apiKey.hashCode().toString() + apiKey.takeLast(4)
        groqCache[cid]?.let { return it }
        return try {
            val req = Request.Builder()
                .url("https://api.groq.com/openai/v1/models")
                .header("Authorization", "Bearer $apiKey")
                .build()
            client.newCall(req).execute().use { resp ->
                if (!resp.isSuccessful) return emptyList()
                val arr = JSONObject(resp.body?.string().orEmpty()).optJSONArray("data") ?: return emptyList()
                val list = mutableListOf<String>()
                for (i in 0 until arr.length()) {
                    val id = arr.getJSONObject(i).optString("id", "")
                    if (id.isNotBlank() && !id.contains("whisper") && !id.contains("tts")) list.add(id)
                }
                if (list.isNotEmpty()) groqCache[cid] = list
                list
            }
        } catch (_: Exception) { emptyList() }
    }

    private fun pickGroqModels(apiKey: String, complex: Boolean): List<String> {
        val pref = if (complex) listOf(
            "openai/gpt-oss-120b", "openai/gpt-oss-20b",
            "llama-3.3-70b-versatile", "qwen/qwen3-32b"
        ) else listOf(
            "openai/gpt-oss-20b", "llama-3.1-8b-instant",
            "openai/gpt-oss-120b", "gemma2-9b-it"
        )
        val avail = fetchGroqModels(apiKey)
        if (avail.isNotEmpty()) {
            val set = avail.toSet()
            val picked = pref.filter { it in set }.toMutableList()
            for (m in avail) {
                if (picked.size >= 3) break
                if (m !in picked && !m.contains("vision") && !m.contains("guard")) picked.add(m)
            }
            if (picked.isNotEmpty()) return picked.take(3)
        }
        return pref.take(3)
    }

    private fun fetchGeminiModels(apiKey: String): List<String> {
        val cid = apiKey.hashCode().toString() + apiKey.takeLast(4)
        geminiCache[cid]?.let { return it }
        return try {
            val url = "https://generativelanguage.googleapis.com/v1beta/models?key=$apiKey"
            val req = Request.Builder().url(url).build()
            client.newCall(req).execute().use { resp ->
                if (!resp.isSuccessful) return emptyList()
                val arr = JSONObject(resp.body?.string().orEmpty()).optJSONArray("models") ?: return emptyList()
                val list = mutableListOf<String>()
                for (i in 0 until arr.length()) {
                    val o = arr.getJSONObject(i)
                    val name = o.optString("name", "").removePrefix("models/")
                    val methods = o.optJSONArray("supportedGenerationMethods")
                    var ok = false
                    if (methods != null) {
                        for (j in 0 until methods.length()) {
                            if (methods.optString(j) == "generateContent") { ok = true; break }
                        }
                    }
                    if (ok && name.contains("gemini") &&
                        !name.contains("embedding") && !name.contains("aqa") && !name.contains("tts")
                    ) list.add(name)
                }
                val sorted = list.sortedBy { m ->
                    when {
                        m == "gemini-2.5-flash" -> 0
                        m == "gemini-2.0-flash" -> 1
                        m.contains("2.5-flash") -> 2
                        m.contains("2.0-flash") -> 3
                        m.contains("flash") -> 4
                        else -> 5
                    }
                }
                if (sorted.isNotEmpty()) geminiCache[cid] = sorted
                sorted
            }
        } catch (_: Exception) { emptyList() }
    }

    private fun pickGeminiModels(apiKey: String): List<String> {
        val pref = listOf(
            "gemini-2.5-flash", "gemini-2.0-flash",
            "gemini-2.5-flash-lite", "gemini-flash-latest"
        )
        val avail = fetchGeminiModels(apiKey)
        if (avail.isNotEmpty()) {
            val set = avail.toSet()
            val picked = pref.filter { it in set }.toMutableList()
            for (m in avail) {
                if (picked.size >= 3) break
                if (m !in picked) picked.add(m)
            }
            if (picked.isNotEmpty()) return picked.take(3)
        }
        return pref.take(3)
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
                for (m in pickGroqModels(k, complex)) {
                    order.add(Candidate("groq", m, k, wantTools, preferStream))
                }
            }
        }
        if (gemKeys.isNotEmpty()) {
            val start = if (gemKeys.size > 1) rr.getAndIncrement() % gemKeys.size else 0
            for (i in gemKeys.indices) {
                val k = gemKeys[(start + i) % gemKeys.size]
                for (m in pickGeminiModels(k)) {
                    order.add(Candidate("gemini", m, k, false, false))
                }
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
            .post(body.toString().toRequestBody(jsonType))
            .build()
        client.newCall(req).execute().use { resp ->
            val raw = resp.body?.string().orEmpty()
            if (!resp.isSuccessful) throw RuntimeException("Groq HTTP ${resp.code}: ${raw.take(160)}")
            val arr = JSONObject(raw).optJSONArray("choices") ?: throw RuntimeException("No choices")
            if (arr.length() == 0) throw RuntimeException("Empty choices")
            return arr.getJSONObject(0).getJSONObject("message").optString("content", "").trim()
        }
    }

    fun callGeminiChat(
        apiKey: String,
        systemPrompt: String,
        history: List<Pair<String, String>>,
        prompt: String
    ): String {
        var lastErr = "Gemini failed"
        for (m in pickGeminiModels(apiKey)) {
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
