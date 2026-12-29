# 1. ToolExecutor: ensure SandboxActivity gets fullscreen=true + simulate/hologram use online
ep = "app/src/main/java/com/smilespreader05/jarvis/ToolExecutor.kt"
e = open(ep, encoding="utf-8").read()
if '"simulate"' not in e:
    e = e.replace(
        "private val holoEngine by lazy { HologramEngine(VaultManager(hardware.appContext)) }",
        "private val holoEngine by lazy { HologramEngine(VaultManager(hardware.appContext)) }"
    )
    case = '''                "simulate" -> {
                    val topic = args.optString("topic")
                    val details = args.optString("details", "")
                    val res = simEngine.generateOnlineOrFallback(topic, details)
                    hardware.openSandbox(res.html)
                    res.summary
                }
                "explore_hologram" -> {
                    val topic = args.optString("topic")
                    val details = args.optString("details", "")
                    val res = holoEngine.generateCustom(topic, details)
                    hardware.openSandbox(res.html)
                    res.summary
                }
'''
    e = e.replace('                else -> "Unknown tool: $name"', case + '                else -> "Unknown tool: $name"')
open(ep, "w", encoding="utf-8").write(e)
print("patched ToolExecutor simulate/hologram online")

# 2. HardwareController.openSandbox: add fullscreen=true
hp = "app/src/main/java/com/smilespreader05/jarvis/HardwareController.kt"
h = open(hp, encoding="utf-8").read()
if 'putExtra("fullscreen"' not in h:
    h = h.replace(
        'val i = Intent(context, SandboxActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)\n            if (html.isNotBlank()) i.putExtra("html", html)',
        'val i = Intent(context, SandboxActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)\n            i.putExtra("fullscreen", true)\n            if (html.isNotBlank()) i.putExtra("html", html)'
    )
    open(hp, "w", encoding="utf-8").write(h)
    print("patched openSandbox fullscreen")

# 3. ReflexBrain: remove early local-only simulator/hologram blocks so NeuralBrain/ToolExecutor generates online first
rf = "app/src/main/java/com/smilespreader05/jarvis/ReflexBrain.kt"
r = open(rf, encoding="utf-8").read()
# Remove hologram early block
r = r.replace('''        // Offline hologram explorer (zoom + explode parts)
        val holo = holoEngine.tryLocal(input)
        if (holo != null) {
            hardware.openSandbox(holo.html)
            return ReflexResult(true, holo.summary)
        }

''', '')
# Remove offline instant simulators early block (keep online via NeuralBrain tool calling)
r = r.replace('''        // Offline instant simulators
        if (lower.contains("simulator") || lower.contains("simulate") || lower.contains("simulation") ||
            lower.contains("mix karo") || lower.contains("mix kar") || lower.contains("reaction batao")) {
            val res = simEngine.tryLocal(input, input)
            if (res != null) {
                hardware.openSandbox(res.html)
                return ReflexResult(true, res.summary)
            }
        }

''', '')
open(rf, "w", encoding="utf-8").write(r)
print("patched ReflexBrain to defer sim/hologram to online AI")

# 4. NeuralStreamer: use SmartRouter candidates
ns = "app/src/main/java/com/smilespreader05/jarvis/NeuralStreamer.kt"
s = open(ns, encoding="utf-8").read()
if "SmartRouter.candidates" not in s:
    old = '''        val apiKey = vault.getGroqKey()
        if (apiKey.isBlank()) return@withContext NeuralBrain.AiResult.Error("Groq key missing")
        val messages = JSONArray()
        messages.put(JSONObject().put("role", "system").put("content", buildPrompt()))
        for ((role, content) in history) {
            messages.put(JSONObject().put("role", role).put("content", content))
        }
        messages.put(JSONObject().put("role", "user").put("content", prompt))
        val model = "llama-3.1-8b-instant"
        try {
            for (round in 0 until 3) {
                val outcome = try {
                    streamer.streamChat(apiKey, model, messages, ToolRegistry.toGroqToolsJson()) { sentence ->
                        onSentence(sentence)
                    }
                } catch (e: Exception) {
                    try {
                        streamer.streamChat(apiKey, "llama-3.3-70b-versatile", messages, null) { sentence ->
                            onSentence(sentence)
                        }
                    } catch (e2: Exception) {
                        throw e2
                    }
                }'''
    new = '''        val candidates = SmartRouter.candidates(vault, prompt, wantTools = true, needsSim = false, preferStream = true)
            .filter { it.provider == "groq" }
        if (candidates.isEmpty()) return@withContext NeuralBrain.AiResult.Error("No Groq API key. Add key in Vault.")
        val messages = JSONArray()
        messages.put(JSONObject().put("role", "system").put("content", buildPrompt()))
        for ((role, content) in history) {
            messages.put(JSONObject().put("role", role).put("content", content))
        }
        messages.put(JSONObject().put("role", "user").put("content", prompt))
        var lastErr = "Stream failed"
        for (cand in candidates) {
            val apiKey = cand.apiKey
            val model = cand.model
            try {
            for (round in 0 until 3) {
                val outcome = try {
                    streamer.streamChat(apiKey, model, messages, ToolRegistry.toGroqToolsJson()) { sentence ->
                        onSentence(sentence)
                    }
                } catch (e: Exception) {
                    val code = Regex("HTTP (\\\\d+)").find(e.message ?: "")?.groupValues?.get(1)?.toIntOrNull() ?: 400
                    SmartRouter.markFailure("groq", model, apiKey, code)
                    throw e
                }'''
    if old in s:
        s = s.replace(old, new)
        # close candidate try/catch at end
        old_end = '''            NeuralBrain.AiResult.Error("Tool loop exceeded")
        } catch (e: Exception) {
            NeuralBrain.AiResult.Error("Stream error: ${e.message}")
        }'''
        new_end = '''            NeuralBrain.AiResult.Error("Tool loop exceeded")
            } catch (e: Exception) {
                lastErr = e.message ?: "Stream error"
            }
        }
        NeuralBrain.AiResult.Error(lastErr)'''
        s = s.replace(old_end, new_end)
        open(ns, "w", encoding="utf-8").write(s)
        print("patched NeuralStreamer SmartRouter")
    else:
        print("WARN: NeuralStreamer old block not found")

# 5. NeuralBrain: use SmartRouter candidates in ask()
nb = "app/src/main/java/com/smilespreader05/jarvis/NeuralBrain.kt"
n = open(nb, encoding="utf-8").read()
if "SmartRouter.candidates" not in n:
    old_ask = '''        withContext(Dispatchers.IO) {
            val groqKey = vault.getGroqKey()
            val geminiKey = vault.getGeminiKey()
            if (groqKey.isBlank() && geminiKey.isBlank())
                return@withContext AiResult.Error("No API key.")
            if (groqKey.isNotBlank()) {
                val r = runToolLoop(groqKey, userPrompt, history)
                if (r is AiResult.Success) return@withContext r
            }
            if (geminiKey.isNotBlank()) {
                val r = geminiText(geminiKey, userPrompt, history)
                if (r is AiResult.Success) return@withContext r
            }
            AiResult.Error("All AI models failed.")
        }'''
    new_ask = '''        withContext(Dispatchers.IO) {
            val needsSim = userPrompt.lowercase().let {
                it.contains("simulat") || it.contains("hologram") || it.contains("mix") || it.contains("reaction")
            }
            val cands = SmartRouter.candidates(vault, userPrompt, wantTools = true, needsSim = needsSim, preferStream = false)
            if (cands.isEmpty()) return@withContext AiResult.Error("No API key. Save Groq/Gemini key in Vault.")
            var lastErr = "All AI models failed"
            for (c in cands) {
                if (c.provider == "groq") {
                    val r = runToolLoop(c.apiKey, c.model, userPrompt, history)
                    if (r is AiResult.Success) {
                        SmartRouter.markSuccess("groq", c.model, c.apiKey)
                        return@withContext r
                    }
                    val code = Regex("HTTP (\\\\d+)").find((r as? AiResult.Error)?.message ?: "")?.groupValues?.get(1)?.toIntOrNull() ?: 500
                    SmartRouter.markFailure("groq", c.model, c.apiKey, code)
                    lastErr = (r as? AiResult.Error)?.message ?: lastErr
                } else if (c.provider == "gemini") {
                    val r = geminiText(c.apiKey, userPrompt, history)
                    if (r is AiResult.Success) {
                        SmartRouter.markSuccess("gemini", c.model, c.apiKey)
                        return@withContext r
                    }
                    lastErr = (r as? AiResult.Error)?.message ?: lastErr
                }
            }
            AiResult.Error(lastErr)
        }'''
    if old_ask in n:
        n = n.replace(old_ask, new_ask)
        # runToolLoop signature must accept model
        n = n.replace(
            'private fun runToolLoop(apiKey: String, userPrompt: String, history: List<Pair<String, String>>): AiResult {',
            'private fun runToolLoop(apiKey: String, model: String, userPrompt: String, history: List<Pair<String, String>>): AiResult {'
        )
        n = n.replace(
            'callGroqTurn(apiKey, "llama-3.3-70b-versatile", msgs)',
            'callGroqTurn(apiKey, model, msgs)'
        )
        n = n.replace(
            'AiResult.Success(turn.content, "llama-3.3-70b")',
            'AiResult.Success(turn.content, model)'
        )
        open(nb, "w", encoding="utf-8").write(n)
        print("patched NeuralBrain SmartRouter")
    else:
        print("WARN: NeuralBrain ask block not found")
