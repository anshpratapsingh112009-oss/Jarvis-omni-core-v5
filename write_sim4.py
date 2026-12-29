# 1. ReflexBrain: offline quick sim triggers
rf = "app/src/main/java/com/smilespreader05/jarvis/ReflexBrain.kt"
s = open(rf, encoding="utf-8").read()
if "SimulationEngine" not in s:
    s = s.replace(
        "private val battery = BatteryAwareManager(context.applicationContext)",
        "private val battery = BatteryAwareManager(context.applicationContext)\n    private val simEngine = SimulationEngine(VaultManager(context.applicationContext))"
    )
    trigger = '''        // Offline instant simulators
        if (lower.contains("simulator") || lower.contains("simulate") || lower.contains("simulation") ||
            lower.contains("mix karo") || lower.contains("mix kar") || lower.contains("reaction batao")) {
            val res = simEngine.tryLocal(input, input)
            if (res != null) {
                hardware.openSandbox(res.html)
                return ReflexResult(true, res.summary)
            }
        }

        val verdict = AegisGuard.inspectCommand(input)'''
    if "val verdict = AegisGuard.inspectCommand(input)" in s:
        s = s.replace("        val verdict = AegisGuard.inspectCommand(input)", trigger)
        open(rf, "w", encoding="utf-8").write(s)
        print("patched ReflexBrain offline simulators")

# 2. NeuralBrain prompt: instruct model about simulate tool
nb = "app/src/main/java/com/smilespreader05/jarvis/NeuralBrain.kt"
n = open(nb, encoding="utf-8").read()
if "simulate" not in n:
    n = n.replace(
        "You have DEVICE TOOLS + CHRONICLE MEMORY + HISAB-KITAB LEDGER tools.",
        "You have DEVICE TOOLS + CHRONICLE MEMORY + HISAB-KITAB LEDGER tools + SIMULATE tool (for visual lung/heart/engine/mechanical/chemical simulations). Use simulate when user asks to see/build a simulator or mix chemicals."
    )
    open(nb, "w", encoding="utf-8").write(n)
    print("patched NeuralBrain prompt with simulate")
