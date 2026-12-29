# ToolRegistry patch
rp = "app/src/main/java/com/smilespreader05/jarvis/ToolRegistry.kt"
r = open(rp, encoding="utf-8").read()
if "sos_emergency" not in r:
    tools = '''        ToolDef("set_sos_phone", "Save trusted emergency contact number for SOS.",
            """{"type":"object","properties":{"phone":{"type":"string"}},"required":["phone"]}"""),
        ToolDef("sos_emergency", "Trigger Emergency SOS: send SMS and call trusted contact.",
            """{"type":"object","properties":{"message":{"type":"string"}}}"""),
        ToolDef("schedule_routine", "Schedule a one-time or repeating JARVIS reminder/routine.",
            """{"type":"object","properties":{"delay_seconds":{"type":"number"},"interval_minutes":{"type":"number"},"message":{"type":"string"}},"required":["message"]}"""),
        ToolDef("get_weather", "Get current weather for a city using wttr.in.",
            """{"type":"object","properties":{"city":{"type":"string"}},"required":["city"]}"""),
        ToolDef("get_news", "Get top 5 India news headlines.",
            """{"type":"object","properties":{}}"""),
        ToolDef("list_downloads", "List recent files in Downloads folder.",
            """{"type":"object","properties":{}}"""),
        ToolDef("read_download_file", "Read text content of a file in Downloads by name.",
            """{"type":"object","properties":{"name":{"type":"string"}},"required":["name"]}""")
'''
    marker = "    )\n\n    fun toGroqToolsJson"
    pos = r.find(marker)
    if pos != -1:
        prefix = r[:pos].rstrip()
        if not prefix.endswith(","):
            prefix += ","
        r = prefix + "\n" + tools + marker + r[pos + len(marker):]
        open(rp, "w", encoding="utf-8").write(r)
        print("patched ToolRegistry")
    else:
        print("WARN: ToolRegistry marker missing")
else:
    print("ToolRegistry already has Step 8 tools")

# ToolExecutor patch
ep = "app/src/main/java/com/smilespreader05/jarvis/ToolExecutor.kt"
e = open(ep, encoding="utf-8").read()
if '"sos_emergency"' not in e:
    e = e.replace(
        "private val backup by lazy { BackupExporter(hardware.appContext) }",
        "private val backup by lazy { BackupExporter(hardware.appContext) }\n    private val sos by lazy { SosManager(hardware.appContext) }\n    private val briefing by lazy { WebBriefing() }\n    private val fileHelper by lazy { FileManagerHelper(hardware.appContext) }"
    )
    cases = '''                "set_sos_phone" -> {
                    VaultManager(hardware.appContext).setTrustedSosPhone(args.optString("phone"))
                    "SOS contact saved"
                }
                "sos_emergency" -> {
                    val phone = VaultManager(hardware.appContext).getTrustedSosPhone()
                    val msg = args.optString("message", "JARVIS SOS: Emergency assistance needed.")
                    sos.triggerSos(phone, msg)
                }
                "schedule_routine" -> {
                    val msg = args.optString("message", "JARVIS Reminder")
                    val delay = args.optLong("delay_seconds", 10L)
                    val interval = args.optLong("interval_minutes", 0L)
                    RoutineScheduler.schedule(hardware.appContext, delay, interval, msg)
                }
                "get_weather" -> briefing.getWeather(args.optString("city", "Delhi"))
                "get_news" -> briefing.getNewsHeadlines()
                "list_downloads" -> fileHelper.listDownloads()
                "read_download_file" -> fileHelper.readDownloadsFile(args.optString("name"))
'''
    e = e.replace('                else -> "Unknown tool: $name"', cases + '                else -> "Unknown tool: $name"')
    open(ep, "w", encoding="utf-8").write(e)
    print("patched ToolExecutor")
else:
    print("ToolExecutor already has Step 8 cases")
