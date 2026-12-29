# 1. ToolRegistry
rp = "app/src/main/java/com/smilespreader05/jarvis/ToolRegistry.kt"
r = open(rp, encoding="utf-8").read()
if '"explore_hologram"' not in r:
    tool = '''        ToolDef("explore_hologram", "Open a Tony Stark style interactive hologram explorer (zoom inside parts, exploded view) for ANY topic: human lung, heart, car engine, gears, mechanical parts, etc.",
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
        print("patched ToolRegistry explore_hologram")

# 2. ToolExecutor
ep = "app/src/main/java/com/smilespreader05/jarvis/ToolExecutor.kt"
e = open(ep, encoding="utf-8").read()
if '"explore_hologram"' not in e:
    e = e.replace(
        "private val simEngine by lazy { SimulationEngine(VaultManager(hardware.appContext)) }",
        "private val simEngine by lazy { SimulationEngine(VaultManager(hardware.appContext)) }\n    private val holoEngine by lazy { HologramEngine(VaultManager(hardware.appContext)) }"
    )
    case = '''                "explore_hologram" -> {
                    val topic = args.optString("topic")
                    val details = args.optString("details", "")
                    val res = holoEngine.generateCustom(topic, details)
                    hardware.openSandbox(res.html)
                    res.summary
                }
'''
    e = e.replace('                else -> "Unknown tool: $name"', case + '                else -> "Unknown tool: $name"')
    open(ep, "w", encoding="utf-8").write(e)
    print("patched ToolExecutor explore_hologram")

# 3. ReflexBrain: prefer HologramEngine before SimulationEngine
rf = "app/src/main/java/com/smilespreader05/jarvis/ReflexBrain.kt"
s = open(rf, encoding="utf-8").read()
if "HologramEngine" not in s:
    s = s.replace(
        "private val simEngine = SimulationEngine(VaultManager(context.applicationContext))",
        "private val simEngine = SimulationEngine(VaultManager(context.applicationContext))\n    private val holoEngine = HologramEngine(VaultManager(context.applicationContext))"
    )
    marker = "        // Offline instant simulators"
    block = '''        // Offline hologram explorer (zoom + explode parts)
        val holo = holoEngine.tryLocal(input)
        if (holo != null) {
            hardware.openSandbox(holo.html)
            return ReflexResult(true, holo.summary)
        }

'''
    if marker in s:
        s = s.replace(marker, block + marker, 1)
        print("patched ReflexBrain hologram block")
    open(rf, "w", encoding="utf-8").write(s)

# 4. NeuralBrain prompt
nb = "app/src/main/java/com/smilespreader05/jarvis/NeuralBrain.kt"
n = open(nb, encoding="utf-8").read()
if "explore_hologram" not in n:
    n = n.replace(
        "Use simulate when user asks to see/build a simulator or mix chemicals.",
        "Use simulate for chemical mix/reactions. Use explore_hologram when user asks for hologram/zoom inside parts/disassemble/andar dikhao (lung, heart, engine, gear, any body/mechanical part)."
    )
    open(nb, "w", encoding="utf-8").write(n)
    print("patched NeuralBrain prompt")
