rp = "app/src/main/java/com/smilespreader05/jarvis/ToolRegistry.kt"
r = open(rp, encoding="utf-8").read()
if "get_location" not in r:
    tools = '''        ToolDef("get_location", "Get current GPS coordinates.",
            """{"type":"object","properties":{}}"""),
        ToolDef("read_sms", "Read recent SMS messages.",
            """{"type":"object","properties":{"limit":{"type":"number"}}}"""),
        ToolDef("read_calls", "Read recent call log entries.",
            """{"type":"object","properties":{"limit":{"type":"number"}}}"""),
        ToolDef("vibrate_pulse", "Trigger a short haptic vibration pulse.",
            """{"type":"object","properties":{"ms":{"type":"number"}}}"""),
        ToolDef("termux_run", "Run a shell command in Termux via com.termux.RUN_COMMAND.",
            """{"type":"object","properties":{"command":{"type":"string"}},"required":["command"]}"""),
        ToolDef("create_dynamic_skill", "Create a custom macro skill trigger -> tool action.",
            """{"type":"object","properties":{"trigger":{"type":"string"},"tool":{"type":"string"},"arg":{"type":"string"},"description":{"type":"string"}},"required":["trigger","tool","arg"]}"""),
        ToolDef("list_dynamic_skills", "List saved custom macro skills.",
            """{"type":"object","properties":{}}""")
'''
    marker = "    )\n\n    fun toGroqToolsJson"
    pos = r.find(marker)
    if pos != -1:
        prefix = r[:pos].rstrip()
        if not prefix.endswith(","):
            prefix += ","
        r = prefix + "\n" + tools + marker + r[pos + len(marker):]
        open(rp, "w", encoding="utf-8").write(r)
        print("patched ToolRegistry Step 9")

ep = "app/src/main/java/com/smilespreader05/jarvis/ToolExecutor.kt"
e = open(ep, encoding="utf-8").read()
if '"get_location"' not in e:
    e = e.replace(
        "private val fileHelper by lazy { FileManagerHelper(hardware.appContext) }",
        "private val fileHelper by lazy { FileManagerHelper(hardware.appContext) }\n    private val adv by lazy { AdvancedHardwareHelper(hardware.appContext) }\n    private val skills by lazy { DynamicSkillEngine(hardware.appContext) }"
    )
    cases = '''                "get_location" -> adv.getLocation()
                "read_sms" -> adv.readRecentSms(args.optInt("limit", 5))
                "read_calls" -> adv.readRecentCalls(args.optInt("limit", 5))
                "vibrate_pulse" -> adv.vibratePulse(args.optLong("ms", 80L))
                "termux_run" -> TermuxBridge.runCommand(hardware.appContext, args.optString("command"))
                "create_dynamic_skill" -> skills.saveSkill(
                    args.optString("trigger"), args.optString("tool"),
                    args.optString("arg"), args.optString("description", "")
                )
                "list_dynamic_skills" -> skills.listSkills()
'''
    e = e.replace('                else -> "Unknown tool: $name"', cases + '                else -> "Unknown tool: $name"')
    open(ep, "w", encoding="utf-8").write(e)
    print("patched ToolExecutor Step 9")

rf = "app/src/main/java/com/smilespreader05/jarvis/ReflexBrain.kt"
s = open(rf, encoding="utf-8").read()
if "DynamicSkillEngine" not in s:
    s = s.replace(
        "val hardware = HardwareController(context.applicationContext)",
        "val hardware = HardwareController(context.applicationContext)\n    private val skills = DynamicSkillEngine(context.applicationContext)\n    private val voiceLock = VoiceLockManager(context.applicationContext)"
    )
    s = s.replace(
        "val verdict = AegisGuard.inspectCommand(input)",
        "val verdict = AegisGuard.inspectCommand(input)\n        if (verdict.blocked) return ReflexResult(true, \"AEGIS ALERT (${verdict.severity}): ${verdict.reason}\")\n        skills.matchSkill(input)?.let { (tool, arg) -> return ReflexResult(true, ToolExecutor(hardware).execute(tool, arg)) }"
    )
    open(rf, "w", encoding="utf-8").write(s)
    print("patched ReflexBrain DynamicSkills")
