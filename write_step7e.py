# 1. Add memoryContext helper in ToolExecutor
exe_path = "app/src/main/java/com/smilespreader05/jarvis/ToolExecutor.kt"
with open(exe_path, "r", encoding="utf-8") as f:
    exe = f.read()
if "fun memoryContext()" not in exe:
    exe = exe.replace(
        "private val backup by lazy { BackupExporter(hardware.appContext) }",
        "private val backup by lazy { BackupExporter(hardware.appContext) }\n    fun memoryContext(): android.content.Context = hardware.appContext"
    )
    with open(exe_path, "w", encoding="utf-8") as f:
        f.write(exe)
    print("added memoryContext() to ToolExecutor")

# 2. Patch NeuralBrain.kt
nb_path = "app/src/main/java/com/smilespreader05/jarvis/NeuralBrain.kt"
with open(nb_path, "r", encoding="utf-8") as f:
    nb = f.read()

if "F.R.I.D.A.Y." not in nb:
    old_block = '''    private val systemPrompt = """
        You are JARVIS (STARK OMNI-CORE V5.0), sharp witty loyal AI assistant.
        Reply in SAME language user used (Hindi/Hinglish/English). Keep short (1-3 sentences).
        You have DEVICE TOOLS. When user asks any device action, CALL the right tool.
        You may call MULTIPLE tools in one turn (e.g. torch on + battery check).
        Never ask "which tool" — just decide and call.
        If user just chats / asks general knowledge, reply normally without tools.
    """.trimIndent()'''
    new_block = '''    private val basePrompt = """
        You are JARVIS (STARK OMNI-CORE V5.0), sharp witty loyal AI assistant.
        Reply in SAME language user used (Hindi/Hinglish/English). Keep short (1-3 sentences).
        Sub-routines:
        - F.R.I.D.A.Y.: expert full-stack coding/debugging in Python, Java, Kotlin, HTML, CSS, JS.
        - E.D.I.T.H.: cybersecurity, OSINT, threat analysis, URL/APK safety.
        - K.A.R.E.N.: exam prep, study planner, structured step-by-step solving.
        You have DEVICE TOOLS + CHRONICLE MEMORY + HISAB-KITAB LEDGER tools.
        When user says remember anything, call save_memory.
        When user adds income/expense or asks balance, call add_hisab / get_hisab_balance.
        Call MULTIPLE tools in one turn if needed. Reply naturally after tool results.
    """.trimIndent()

    private fun buildPrompt(): String {
        val mem = try { ChronicleDb(hardware.appContext).allMemoriesText(20) } catch (_: Exception) { "No saved memories." }
        return basePrompt + "\\n\\nSaved User Memory (Chronicle):\\n" + mem
    }'''
    if old_block in nb:
        nb = nb.replace(old_block, new_block)
    else:
        nb = nb.replace('private val systemPrompt = """', 'private val basePrompt = """\n        You are JARVIS (STARK OMNI-CORE V5.0). Sub-routines: F.R.I.D.A.Y., E.D.I.T.H., K.A.R.E.N.\n    """.trimIndent()\n    private fun buildPrompt(): String = basePrompt\n    private val systemPrompt = """')
    nb = nb.replace(
        "private val executor = ToolExecutor(hardware)",
        "private val executor = ToolExecutor(hardware)\n    private val hardwareRef = hardware"
    )
    nb = nb.replace(
        'messages.put(JSONObject().put("role", "system").put("content", systemPrompt))',
        'messages.put(JSONObject().put("role", "system").put("content", buildPrompt()))'
    )
    with open(nb_path, "w", encoding="utf-8") as f:
        f.write(nb)
    print("patched NeuralBrain")
else:
    print("NeuralBrain already patched")

# 3. Patch NeuralStreamer.kt
ns_path = "app/src/main/java/com/smilespreader05/jarvis/NeuralStreamer.kt"
with open(ns_path, "r", encoding="utf-8") as f:
    ns = f.read()

if "F.R.I.D.A.Y." not in ns:
    ns = ns.replace(
        'private val systemPrompt = """',
        '''private val systemPrompt = """
        You are JARVIS (STARK OMNI-CORE V5.0), sharp, witty, loyal AI assistant.
        Reply in the SAME language the user used (Hindi/Hinglish/English).
        Keep replies SHORT (1-3 sentences) — live voice call.
        Sub-routines: F.R.I.D.A.Y. (coding), E.D.I.T.H. (cybersecurity/OSINT), K.A.R.E.N. (study/strategy).
        You have DEVICE TOOLS + CHRONICLE MEMORY + HISAB-KITAB LEDGER tools.
        Use tools automatically for device actions, memory, or ledger.
        After tools run, give a short spoken confirmation.
    """.trimIndent()

    private fun buildPrompt(): String {
        val mem = try { ChronicleDb(executor.memoryContext()).allMemoriesText(20) } catch (_: Exception) { "No saved memories." }
        return systemPrompt + "\\n\\nSaved User Memory (Chronicle):\\n" + mem
    }

    private val oldPrompt = """'''
    )
    ns = ns.replace(
        'messages.put(JSONObject().put("role", "system").put("content", systemPrompt))',
        'messages.put(JSONObject().put("role", "system").put("content", buildPrompt()))'
    )
    with open(ns_path, "w", encoding="utf-8") as f:
        f.write(ns)
    print("patched NeuralStreamer")
else:
    print("NeuralStreamer already patched")
