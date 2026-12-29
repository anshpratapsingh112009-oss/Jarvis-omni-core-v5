tail = '''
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
        return "Hisab saved: $sign₹$amount ($m) ${note.trim()}\\n${getBalanceSummary()}"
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
                sb.append("$date $sign₹${c.getDouble(1)} (${c.getString(2)}) ${c.getString(3)}\\n")
            }
        }
        return if (sb.isBlank()) "No ledger entries yet." else sb.toString().trim()
    }

    // ---- Exports ----
    private fun csvEscape(s: String): String {
        return if (s.contains(",") || s.contains("\\"") || s.contains("\\n"))
            "\\"" + s.replace("\\"", "\\"\\"") + "\\"" else s
    }

    fun exportLedgerCsv(): String {
        val sb = StringBuilder("Date,Type,Amount,Method,Note\\n")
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
                    .append(csvEscape(c.getString(4) ?: "")).append("\\n")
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
'''
with open("app/src/main/java/com/smilespreader05/jarvis/ChronicleDb.kt", "a", encoding="utf-8") as f:
    f.write(tail)
print("appended ChronicleDb.kt part 2")
