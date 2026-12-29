# 1. ToolRegistry: add simulate tool
rp = "app/src/main/java/com/smilespreader05/jarvis/ToolRegistry.kt"
r = open(rp, encoding="utf-8").read()
if '"simulate"' not in r:
    tool = '''        ToolDef("simulate", "Launch an interactive visual simulator (HTML/Canvas) for ANY concept: human lung, heart, car engine, mechanical parts, chemical mixing/reactions, physics, etc.",
            """{"type":"object","properties":{"topic":{"type":"string"},"details":{"type":"string"}},"required":["topic"]}"""),
'''
    marker = "    )\n\n    fun toGroqToolsJson"
    pos = r.find(marker)
    if pos != -1:
        prefix = r[:pos].rstrip()
        if not prefix.endswith(","):
            prefix += ","
        r = prefix + "\n" + tool + marker + r[pos + len(marker):]
        open(rp, "w", encoding="utf-8").write(r)
        print("patched ToolRegistry with simulate")

# 2. ToolExecutor: add sim engine + case
ep = "app/src/main/java/com/smilespreader05/jarvis/ToolExecutor.kt"
e = open(ep, encoding="utf-8").read()
if '"simulate"' not in e:
    e = e.replace(
        "private val skills by lazy { DynamicSkillEngine(hardware.appContext) }",
        "private val skills by lazy { DynamicSkillEngine(hardware.appContext) }\n    private val simEngine by lazy { SimulationEngine(VaultManager(hardware.appContext)) }"
    )
    case = '''                "simulate" -> {
                    val topic = args.optString("topic")
                    val details = args.optString("details", "")
                    val res = simEngine.generateCustomWithLlm(topic, details)
                    hardware.openSandbox(res.html)
                    res.summary
                }
'''
    e = e.replace('                else -> "Unknown tool: $name"', case + '                else -> "Unknown tool: $name"')
    open(ep, "w", encoding="utf-8").write(e)
    print("patched ToolExecutor with simulate")
