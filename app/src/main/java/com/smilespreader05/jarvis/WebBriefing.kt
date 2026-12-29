package com.smilespreader05.jarvis

import android.net.Uri
import okhttp3.OkHttpClient
import okhttp3.Request
import java.util.concurrent.TimeUnit

class WebBriefing {
    private val client = OkHttpClient.Builder()
        .connectTimeout(10, TimeUnit.SECONDS)
        .readTimeout(15, TimeUnit.SECONDS)
        .build()

    fun getWeather(city: String): String {
        val c = city.trim().ifBlank { "Delhi" }
        return try {
            val url = "https://wttr.in/${Uri.encode(c)}?format=3"
            val req = Request.Builder().url(url).header("User-Agent", "curl/8.0").build()
            client.newCall(req).execute().use { resp ->
                if (!resp.isSuccessful) return "Weather HTTP ${resp.code}"
                resp.body?.string()?.trim()?.ifBlank { "Weather unavailable" } ?: "Weather unavailable"
            }
        } catch (e: Exception) {
            "Weather error: ${e.message}"
        }
    }

    fun getNewsHeadlines(): String {
        return try {
            val url = "https://news.google.com/rss?hl=en-IN&gl=IN&ceid=IN:en"
            val req = Request.Builder().url(url).build()
            client.newCall(req).execute().use { resp ->
                if (!resp.isSuccessful) return "News HTTP ${resp.code}"
                val xml = resp.body?.string().orEmpty()
                val matches = Regex("<title>(.*?)</title>", RegexOption.DOT_MATCHES_ALL)
                    .findAll(xml)
                    .map { it.groupValues[1].replace("<![CDATA[", "").replace("]]>", "").trim() }
                    .filter { it.isNotBlank() && !it.equals("Google News", true) }
                    .take(5)
                    .toList()
                if (matches.isEmpty()) "No news headlines" else matches.joinToString("\n") { "• $it" }
            }
        } catch (e: Exception) {
            "News error: ${e.message}"
        }
    }
}
