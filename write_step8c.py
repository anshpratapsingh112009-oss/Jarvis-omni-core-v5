web = r'''package com.smilespreader05.jarvis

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
'''
open("app/src/main/java/com/smilespreader05/jarvis/WebBriefing.kt", "w", encoding="utf-8").write(web)

files = r'''package com.smilespreader05.jarvis

import android.content.ContentUris
import android.content.Context
import android.os.Build
import android.os.Environment
import android.provider.MediaStore
import java.io.File

class FileManagerHelper(private val context: Context) {

    fun listDownloads(limit: Int = 20): String {
        return try {
            if (Build.VERSION.SDK_INT >= 29) {
                val uri = MediaStore.Downloads.EXTERNAL_CONTENT_URI
                val proj = arrayOf(
                    MediaStore.Downloads._ID,
                    MediaStore.Downloads.DISPLAY_NAME,
                    MediaStore.Downloads.SIZE
                )
                val sb = StringBuilder()
                context.contentResolver.query(
                    uri, proj, null, null, "${MediaStore.Downloads.DATE_ADDED} DESC"
                )?.use { c ->
                    var count = 0
                    while (c.moveToNext() && count < limit) {
                        val name = c.getString(1) ?: "?"
                        val size = c.getLong(2)
                        sb.append("- $name (${size / 1024} KB)\n")
                        count++
                    }
                }
                if (sb.isBlank()) "No files in Downloads" else sb.toString().trim()
            } else {
                val dir = Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS)
                val list = dir.listFiles()?.take(limit)?.joinToString("\n") { "- ${it.name} (${it.length() / 1024} KB)" }
                list?.ifBlank { "Downloads empty" } ?: "Downloads unavailable"
            }
        } catch (e: Exception) {
            "List files error: ${e.message}"
        }
    }

    fun readDownloadsFile(nameQuery: String): String {
        val q = nameQuery.trim()
        if (q.isBlank()) return "File name required"
        return try {
            if (Build.VERSION.SDK_INT >= 29) {
                val uri = MediaStore.Downloads.EXTERNAL_CONTENT_URI
                val proj = arrayOf(MediaStore.Downloads._ID, MediaStore.Downloads.DISPLAY_NAME)
                context.contentResolver.query(
                    uri, proj, "${MediaStore.Downloads.DISPLAY_NAME} LIKE ?",
                    arrayOf("%$q%"), "${MediaStore.Downloads.DATE_ADDED} DESC"
                )?.use { c ->
                    if (!c.moveToFirst()) return "File not found: $q"
                    val id = c.getLong(0)
                    val fileUri = ContentUris.withAppendedId(uri, id)
                    context.contentResolver.openInputStream(fileUri)?.use { input ->
                        val bytes = input.readBytes()
                        val text = String(bytes, Charsets.UTF_8).take(4000)
                        return "File content (${bytes.size} bytes):\n$text"
                    } ?: return "Could not open file"
                }
                "File not found: $q"
            } else {
                val dir = Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS)
                val f = dir.listFiles()?.firstOrNull { it.name.contains(q, ignoreCase = true) }
                    ?: return "File not found: $q"
                val text = f.readText(Charsets.UTF_8).take(4000)
                "File content (${f.length()} bytes):\n$text"
            }
        } catch (e: Exception) {
            "Read file error: ${e.message}"
        }
    }
}
'''
open("app/src/main/java/com/smilespreader05/jarvis/FileManagerHelper.kt", "w", encoding="utf-8").write(files)
print("wrote WebBriefing.kt + FileManagerHelper.kt")
