content = '''package com.smilespreader05.jarvis

import android.content.ContentValues
import android.content.Context
import android.os.Build
import android.os.Environment
import android.provider.MediaStore
import java.io.File
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

class BackupExporter(private val context: Context) {

    private fun timestamp(): String =
        SimpleDateFormat("yyyyMMdd_HHmmss", Locale.getDefault()).format(Date())

    fun exportLedgerCsv(db: ChronicleDb): String {
        val csv = db.exportLedgerCsv()
        val name = "jarvis_ledger_${timestamp()}.csv"
        return saveToDownloads(name, "text/csv", csv)
    }

    fun exportFullJson(db: ChronicleDb): String {
        val json = db.exportAllJson()
        val name = "jarvis_backup_${timestamp()}.json"
        return saveToDownloads(name, "application/json", json)
    }

    private fun saveToDownloads(filename: String, mime: String, content: String): String {
        return try {
            if (Build.VERSION.SDK_INT >= 29) {
                val values = ContentValues().apply {
                    put(MediaStore.Downloads.DISPLAY_NAME, filename)
                    put(MediaStore.Downloads.MIME_TYPE, mime)
                    put(MediaStore.Downloads.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS + "/JARVIS")
                }
                val resolver = context.contentResolver
                val uri = resolver.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, values)
                    ?: return "Failed to create Download file"
                resolver.openOutputStream(uri)?.use { out ->
                    out.write(content.toByteArray(Charsets.UTF_8))
                } ?: return "Failed to open output stream"
                "Exported: Downloads/JARVIS/$filename"
            } else {
                val dir = File(
                    Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS),
                    "JARVIS"
                )
                if (!dir.exists()) dir.mkdirs()
                val file = File(dir, filename)
                file.writeText(content, Charsets.UTF_8)
                "Exported: ${file.absolutePath}"
            }
        } catch (e: Exception) {
            "Export error: ${e.message}"
        }
    }
}
'''
with open("app/src/main/java/com/smilespreader05/jarvis/BackupExporter.kt", "w", encoding="utf-8") as f:
    f.write(content)
print("wrote BackupExporter.kt")
