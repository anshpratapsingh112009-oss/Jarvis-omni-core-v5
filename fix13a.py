vp = "app/src/main/java/com/smilespreader05/jarvis/VaultManager.kt"
v = open(vp, encoding="utf-8").read()

old_block = '''    fun getGroqKey(): String = (prefs.getString(KEY_GROQ, "") ?: "").trim().replace("\\n", "").replace("\\r", "")
    fun getGeminiKey(): String = (prefs.getString(KEY_GEMINI, "") ?: "").trim().replace("\\n", "").replace("\\r", "")
    fun hasAnyKey(): Boolean = getGroqKey().isNotBlank() || getGeminiKey().isNotBlank()'''

new_block = '''    fun getGroqKeys(): List<String> =
        (prefs.getString(KEY_GROQ, "") ?: "")
            .split(Regex("[,\\\\n;\\\\s]+"))
            .map { it.trim() }
            .filter { it.isNotBlank() }

    fun getGeminiKeys(): List<String> =
        (prefs.getString(KEY_GEMINI, "") ?: "")
            .split(Regex("[,\\\\n;\\\\s]+"))
            .map { it.trim() }
            .filter { it.isNotBlank() }

    fun getGroqKey(): String = getGroqKeys().firstOrNull() ?: ""
    fun getGeminiKey(): String = getGeminiKeys().firstOrNull() ?: ""
    fun hasAnyKey(): Boolean = getGroqKeys().isNotEmpty() || getGeminiKeys().isNotEmpty()'''

if old_block in v:
    v = v.replace(old_block, new_block)
    open(vp, "w", encoding="utf-8").write(v)
    print("patched VaultManager multi-key")
else:
    print("WARN: VaultManager old block not found, trying fallback")
    v = v.replace(
        'fun getGroqKey(): String = prefs.getString(KEY_GROQ, "") ?: ""',
        'fun getGroqKeys(): List<String> = (prefs.getString(KEY_GROQ, "") ?: "").split(Regex("[,\\\\n;\\\\s]+")).map { it.trim() }.filter { it.isNotBlank() }\n    fun getGroqKey(): String = getGroqKeys().firstOrNull() ?: ""'
    )
    v = v.replace(
        'fun getGeminiKey(): String = prefs.getString(KEY_GEMINI, "") ?: ""',
        'fun getGeminiKeys(): List<String> = (prefs.getString(KEY_GEMINI, "") ?: "").split(Regex("[,\\\\n;\\\\s]+")).map { it.trim() }.filter { it.isNotBlank() }\n    fun getGeminiKey(): String = getGeminiKeys().firstOrNull() ?: ""'
    )
    open(vp, "w", encoding="utf-8").write(v)

sr = r'''package com.smilespreader05.jarvis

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
'''

open("app/src/main/java/com/smilespreader05/jarvis/SmartRouter.kt", "w", encoding="utf-8").write(sr)
print("wrote SmartRouter.kt part 1")
