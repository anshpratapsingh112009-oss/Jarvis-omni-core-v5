package com.smilespreader05.jarvis

import android.content.Context
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.OkHttpClient
import okhttp3.Request
import org.json.JSONObject
import java.util.concurrent.TimeUnit

class OtaSkillEngine(context: Context) {

    private val prefs = context.applicationContext
        .getSharedPreferences("jarvis_ota_prefs", Context.MODE_PRIVATE)

    private val client = OkHttpClient.Builder()
        .connectTimeout(12, TimeUnit.SECONDS)
        .readTimeout(15, TimeUnit.SECONDS)
        .build()

    private val urls = listOf(
        "https://raw.githubusercontent.com/anshpratapsingh112009-oss/Jarvis-omni-core-v5/main/ota_patch.json",
        "https://raw.githubusercontent.com/anshpratapsingh112009-oss/Jarvis-android-v3/main/ota_patch.json"
    )

    suspend fun syncPatch(): String = withContext(Dispatchers.IO) {
        var lastErr = "OTA fetch failed"
        for (url in urls) {
            try {
                val req = Request.Builder().url(url).build()
                client.newCall(req).execute().use { resp ->
                    if (!resp.isSuccessful) {
                        lastErr = "HTTP ${resp.code}"
                        return@use
                    }
                    val raw = resp.body?.string().orEmpty().trim()
                    if (raw.isEmpty()) {
                        lastErr = "Empty patch"
                        return@use
                    }
                    val json = JSONObject(raw)
                    val version = json.optString("version", "1.0")
                    val skills = json.optJSONArray("skills")
                    val count = skills?.length() ?: 0
                    prefs.edit()
                        .putString("ota_raw", raw)
                        .putString("ota_version", version)
                        .putInt("ota_skill_count", count)
                        .putLong("ota_last_sync", System.currentTimeMillis())
                        .apply()
                    return@withContext "OTA Synced v$version ($count skills loaded)"
                }
            } catch (e: Exception) {
                lastErr = e.message ?: "network error"
            }
        }
        "OTA: $lastErr"
    }
}
