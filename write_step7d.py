# 1. Expose context in HardwareController
hw_path = "app/src/main/java/com/smilespreader05/jarvis/HardwareController.kt"
with open(hw_path, "r", encoding="utf-8") as f:
    hw = f.read()
if "val appContext: Context" not in hw:
    hw = hw.replace(
        "class HardwareController(private val context: Context) {",
        "class HardwareController(private val context: Context) {\n    val appContext: Context get() = context"
    )
    with open(hw_path, "w", encoding="utf-8") as f:
        f.write(hw)
    print("updated HardwareController with appContext")

# 2. Update ToolRegistry
reg_path = "app/src/main/java/com/smilespreader05/jarvis/ToolRegistry.kt"
with open(reg_path, "r", encoding="utf-8") as f:
    reg = f.read()

if "save_memory" not in reg:
    new_tools = '''        ToolDef("save_memory", "Permanently remember a fact/key-value about the user, family, shop, or preference.",
            """{"type":"object","properties":{"key":{"type":"string"},"value":{"type":"string"}},"required":["key","value"]}"""),
        ToolDef("recall_memory", "Search or recall saved memories/facts by keyword. Pass empty query to list all.",
            """{"type":"object","properties":{"query":{"type":"string"}}}"""),
        ToolDef("forget_memory", "Delete a saved memory by key.",
            """{"type":"object","properties":{"key":{"type":"string"}},"required":["key"]}"""),
        ToolDef("add_hisab", "Add an income or expense entry to Dukaan/Hisab-Kitab ledger.",
            """{"type":"object","properties":{"type":{"type":"string","enum":["income","expense"]},"amount":{"type":"number"},"method":{"type":"string","enum":["cash","upi"]},"note":{"type":"string"}},"required":["type","amount"]}"""),
        ToolDef("get_hisab_balance", "Get live Hisab-Kitab net balance, total income, expense, cash and UPI breakdown, plus recent entries.",
            """{"type":"object","properties":{}}"""),
        ToolDef("export_backup", "Export ledger CSV or full JSON backup to Downloads/JARVIS folder.",
            """{"type":"object","properties":{"format":{"type":"string","enum":["csv","json"]}},"required":["format"]}""")
'''
    marker = "    )\n\n    fun toGroqToolsJson"
    pos = reg.find(marker)
    if pos != -1:
        prefix = reg[:pos].rstrip()
        if not prefix.endswith(","):
            prefix += ","
        reg = prefix + "\n" + new_tools + marker + reg[pos + len(marker):]
        with open(reg_path, "w", encoding="utf-8") as f:
            f.write(reg)
        print("updated ToolRegistry with memory & ledger tools")
    else:
        print("WARN: ToolRegistry marker not found")
else:
    print("ToolRegistry already has memory/ledger tools")

# 3. Update ToolExecutor
exe_path = "app/src/main/java/com/smilespreader05/jarvis/ToolExecutor.kt"
with open(exe_path, "r", encoding="utf-8") as f:
    exe = f.read()

if '"save_memory"' not in exe:
    exe = exe.replace(
        "class ToolExecutor(private val hardware: HardwareController) {",
        "class ToolExecutor(private val hardware: HardwareController) {\n    private val chronicle by lazy { ChronicleDb(hardware.appContext) }\n    private val backup by lazy { BackupExporter(hardware.appContext) }"
    )
    cases = '''                "save_memory" -> chronicle.rememberFact(args.optString("key"), args.optString("value"))
                "recall_memory" -> {
                    val q = args.optString("query", "").trim()
                    if (q.isBlank()) chronicle.allMemoriesText(30) else chronicle.searchMemories(q)
                }
                "forget_memory" -> chronicle.forgetFact(args.optString("key"))
                "add_hisab" -> {
                    val amt = args.optDouble("amount", 0.0)
                    val type = args.optString("type", "expense")
                    val method = args.optString("method", "cash")
                    val note = args.optString("note", "")
                    chronicle.addLedger(type, amt, method, note)
                }
                "get_hisab_balance" -> {
                    val bal = chronicle.getBalanceSummary()
                    val recent = chronicle.recentLedger(8)
                    "$bal\\nRecent:\\n$recent"
                }
                "export_backup" -> {
                    val fmt = args.optString("format", "csv").lowercase()
                    if (fmt == "json") backup.exportFullJson(chronicle)
                    else backup.exportLedgerCsv(chronicle)
                }
'''
    exe = exe.replace('                else -> "Unknown tool: $name"', cases + '                else -> "Unknown tool: $name"')
    with open(exe_path, "w", encoding="utf-8") as f:
        f.write(exe)
    print("updated ToolExecutor with memory & ledger cases")
else:
    print("ToolExecutor already has memory/ledger cases")
