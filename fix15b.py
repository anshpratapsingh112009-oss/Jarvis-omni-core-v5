p = "app/src/main/java/com/smilespreader05/jarvis/ReflexBrain.kt"
s = open(p, encoding="utf-8").read()

# Ensure engines are declared
if "private val simEngine" not in s:
    s = s.replace(
        "private val battery = BatteryAwareManager(context.applicationContext)",
        "private val battery = BatteryAwareManager(context.applicationContext)\n    private val simEngine = SimulationEngine(VaultManager(context.applicationContext))\n    private val holoEngine = HologramEngine(VaultManager(context.applicationContext))"
    )

if "holoEngine.tryLocal" not in s:
    anchor = '''        val verdict = AegisGuard.inspectCommand(input)
        if (verdict.blocked) {
            return ReflexResult(true, "AEGIS ALERT (${verdict.severity}): ${verdict.reason}")
        }'''
    add = '''        val verdict = AegisGuard.inspectCommand(input)
        if (verdict.blocked) {
            return ReflexResult(true, "AEGIS ALERT (${verdict.severity}): ${verdict.reason}")
        }

        // Instant 0ms offline Hologram / Simulator for known topics
        if (lower.contains("hologram") || lower.contains("simulat") ||
            lower.contains("mix karo") || lower.contains("mix kar") ||
            lower.contains("reaction") || lower.contains("lung") ||
            lower.contains("engine") || lower.contains("heart") ||
            lower.contains("gear")
        ) {
            val holo = holoEngine.tryLocal(input)
            if (holo != null) {
                hardware.openSandbox(holo.html)
                return ReflexResult(true, holo.summary)
            }
            val sim = simEngine.tryLocal(input, input)
            if (sim != null) {
                hardware.openSandbox(sim.html)
                return ReflexResult(true, sim.summary)
            }
        }'''
    if anchor in s:
        s = s.replace(anchor, add, 1)
        print("restored local hologram/simulator in ReflexBrain")
    else:
        print("WARN: ReflexBrain Aegis anchor not found")
else:
    print("ReflexBrain already has local holoEngine.tryLocal")

open(p, "w", encoding="utf-8").write(s)
print("ReflexBrain patched")
