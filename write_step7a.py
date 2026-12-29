content = '''package com.smilespreader05.jarvis

import android.content.ContentValues
import android.content.Context
import android.database.sqlite.SQLiteDatabase
import android.database.sqlite.SQLiteOpenHelper
import org.json.JSONArray
import org.json.JSONObject
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

class ChronicleDb(context: Context) :
    SQLiteOpenHelper(context.applicationContext, DB_NAME, null, DB_VERSION) {

    companion object {
        private const val DB_NAME = "jarvis_chronicle.db"
        private const val DB_VERSION = 1
        private const val T_MEM = "memories"
        private const val T_LEDGER = "ledger"
    }

    override fun onCreate(db: SQLiteDatabase) {
        db.execSQL(
            """CREATE TABLE $T_MEM (
                k TEXT PRIMARY KEY,
                v TEXT NOT NULL,
                updated_at INTEGER NOT NULL
            )"""
        )
        db.execSQL(
            """CREATE TABLE $T_LEDGER (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL,
                amount REAL NOT NULL,
                method TEXT NOT NULL,
                note TEXT,
                ts INTEGER NOT NULL
            )"""
        )
    }

    override fun onUpgrade(db: SQLiteDatabase, oldVersion: Int, newVersion: Int) {}

    // ---- Chronicle Memory ----
    fun rememberFact(key: String, value: String): String {
        val k = key.trim().lowercase().replace(Regex("\\s+"), "_")
        if (k.isBlank()) return "Empty memory key"
        val cv = ContentValues().apply {
            put("k", k)
            put("v", value.trim())
            put("updated_at", System.currentTimeMillis())
        }
        writableDatabase.insertWithOnConflict(T_MEM, null, cv, SQLiteDatabase.CONFLICT_REPLACE)
        return "Remembered $k = ${value.trim()}"
    }

    fun recallFact(key: String): String? {
        val k = key.trim().lowercase().replace(Regex("\\s+"), "_")
        readableDatabase.query(
            T_MEM, arrayOf("v"), "k = ?", arrayOf(k), null, null, null
        ).use { c ->
            if (c.moveToFirst()) return c.getString(0)
        }
        return null
    }

    fun forgetFact(key: String): String {
        val k = key.trim().lowercase().replace(Regex("\\s+"), "_")
        val rows = writableDatabase.delete(T_MEM, "k = ?", arrayOf(k))
        return if (rows > 0) "Forgot $k" else "No memory found for $k"
    }

    fun allMemories(limit: Int = 50): List<Pair<String, String>> {
        val list = mutableListOf<Pair<String, String>>()
        readableDatabase.query(
            T_MEM, arrayOf("k", "v"), null, null, null, null, "updated_at DESC", limit.toString()
        ).use { c ->
            while (c.moveToNext()) {
                list.add(c.getString(0) to c.getString(1))
            }
        }
        return list
    }

    fun allMemoriesText(limit: Int = 20): String {
        val list = allMemories(limit)
        if (list.isEmpty()) return "No saved memories yet."
        return list.joinToString("\\n") { "- ${it.first}: ${it.second}" }
    }

    fun searchMemories(query: String): String {
        val q = "%${query.trim().lowercase()}%"
        val list = mutableListOf<String>()
        readableDatabase.query(
            T_MEM, arrayOf("k", "v"), "k LIKE ? OR lower(v) LIKE ?",
            arrayOf(q, q), null, null, "updated_at DESC", "20"
        ).use { c ->
            while (c.moveToNext()) {
                list.add("${c.getString(0)}: ${c.getString(1)}")
            }
        }
        return if (list.isEmpty()) "No matching memory for '$query'" else list.joinToString("\\n")
    }
'''
with open("app/src/main/java/com/smilespreader05/jarvis/ChronicleDb.kt", "w", encoding="utf-8") as f:
    f.write(content)
print("wrote ChronicleDb.kt part 1")
