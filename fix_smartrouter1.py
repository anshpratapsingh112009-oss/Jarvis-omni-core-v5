content = r'''package com.smilespreader05.jarvis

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
'''
open("app/src/main/java/com/smilespreader05/jarvis/SmartRouter.kt", "w", encoding="utf-8").write(content)
print("wrote SmartRouter.kt part 1")
