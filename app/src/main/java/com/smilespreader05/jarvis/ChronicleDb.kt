package com.smilespreader05.jarvis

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
        val k = key.trim().lowercase().replace(Regex("\s+"), "_")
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
        val k = key.trim().lowercase().replace(Regex("\s+"), "_")
        readableDatabase.query(
            T_MEM, arrayOf("v"), "k = ?", arrayOf(k), null, null, null
        ).use { c ->
            if (c.moveToFirst()) return c.getString(0)
        }
        return null
    }

    fun forgetFact(key: String): String {
        val k = key.trim().lowercase().replace(Regex("\s+"), "_")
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
        return list.joinToString("\n") { "- ${it.first}: ${it.second}" }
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
        return if (list.isEmpty()) "No matching memory for '$query'" else list.joinToString("\n")
    }

    // ---- Dukaan / Hisab-Kitab Ledger ----
    fun addLedger(type: String, amount: Double, method: String, note: String): String {
        val t = if (type.lowercase().startsWith("exp") || type.lowercase().contains("kharch") || type.lowercase().contains("out"))
            "expense" else "income"
        if (amount <= 0.0) return "Invalid amount"
        val m = method.trim().ifBlank { "cash" }.lowercase()
        val cv = ContentValues().apply {
            put("type", t)
            put("amount", amount)
            put("method", m)
            put("note", note.trim())
            put("ts", System.currentTimeMillis())
        }
        writableDatabase.insert(T_LEDGER, null, cv)
        val sign = if (t == "income") "+" else "-"
        return "Hisab saved: $sign₹$amount ($m) ${note.trim()}\n${getBalanceSummary()}"
    }

    fun getBalanceSummary(): String {
        var income = 0.0
        var expense = 0.0
        var cash = 0.0
        var upi = 0.0
        readableDatabase.rawQuery(
            "SELECT type, method, SUM(amount) FROM $T_LEDGER GROUP BY type, method", null
        ).use { c ->
            while (c.moveToNext()) {
                val type = c.getString(0)
                val method = c.getString(1).lowercase()
                val sum = c.getDouble(2)
                if (type == "income") {
                    income += sum
                    if (method.contains("upi") || method.contains("online") || method.contains("gpay") || method.contains("paytm")) upi += sum else cash += sum
                } else {
                    expense += sum
                    if (method.contains("upi") || method.contains("online") || method.contains("gpay") || method.contains("paytm")) upi -= sum else cash -= sum
                }
            }
        }
        val net = income - expense
        return "Hisab Balance: Net ₹${"%.2f".format(net)} | Income ₹${"%.2f".format(income)} | Expense ₹${"%.2f".format(expense)} | Cash ₹${"%.2f".format(cash)} | UPI ₹${"%.2f".format(upi)}"
    }

    fun recentLedger(limit: Int = 15): String {
        val sb = StringBuilder()
        readableDatabase.query(
            T_LEDGER, arrayOf("type", "amount", "method", "note", "ts"),
            null, null, null, null, "ts DESC", limit.toString()
        ).use { c ->
            while (c.moveToNext()) {
                val date = SimpleDateFormat("dd/MM HH:mm", Locale.getDefault()).format(Date(c.getLong(4)))
                val sign = if (c.getString(0) == "income") "+" else "-"
                sb.append("$date $sign₹${c.getDouble(1)} (${c.getString(2)}) ${c.getString(3)}\n")
            }
        }
        return if (sb.isBlank()) "No ledger entries yet." else sb.toString().trim()
    }

    // ---- Exports ----
    private fun csvEscape(s: String): String {
        return if (s.contains(",") || s.contains("\"") || s.contains("\n"))
            "\"" + s.replace("\"", "\"\"") + "\"" else s
    }

    fun exportLedgerCsv(): String {
        val sb = StringBuilder("Date,Type,Amount,Method,Note\n")
        readableDatabase.query(
            T_LEDGER, arrayOf("ts", "type", "amount", "method", "note"),
            null, null, null, null, "ts ASC"
        ).use { c ->
            while (c.moveToNext()) {
                val date = SimpleDateFormat("yyyy-MM-dd HH:mm:ss", Locale.getDefault()).format(Date(c.getLong(0)))
                sb.append(date).append(",")
                    .append(csvEscape(c.getString(1))).append(",")
                    .append(c.getDouble(2)).append(",")
                    .append(csvEscape(c.getString(3))).append(",")
                    .append(csvEscape(c.getString(4) ?: "")).append("\n")
            }
        }
        return sb.toString()
    }

    fun exportAllJson(): String {
        val root = JSONObject()
        root.put("exported_at", System.currentTimeMillis())
        val memArr = JSONArray()
        for ((k, v) in allMemories(200)) {
            memArr.put(JSONObject().put("key", k).put("value", v))
        }
        root.put("memories", memArr)
        val ledArr = JSONArray()
        readableDatabase.query(
            T_LEDGER, arrayOf("id", "type", "amount", "method", "note", "ts"),
            null, null, null, null, "ts ASC"
        ).use { c ->
            while (c.moveToNext()) {
                ledArr.put(
                    JSONObject()
                        .put("id", c.getLong(0))
                        .put("type", c.getString(1))
                        .put("amount", c.getDouble(2))
                        .put("method", c.getString(3))
                        .put("note", c.getString(4) ?: "")
                        .put("ts", c.getLong(5))
                )
            }
        }
        root.put("ledger", ledArr)
        root.put("balance_summary", getBalanceSummary())
        return root.toString(2)
    }
}
