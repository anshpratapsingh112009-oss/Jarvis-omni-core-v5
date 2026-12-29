# 1. VaultManager trim keys
vp = "app/src/main/java/com/smilespreader05/jarvis/VaultManager.kt"
v = open(vp, encoding="utf-8").read()
if 'replace("\\n"' not in v:
    v = v.replace(
        'fun getGroqKey(): String = prefs.getString(KEY_GROQ, "") ?: ""',
        'fun getGroqKey(): String = (prefs.getString(KEY_GROQ, "") ?: "").trim().replace("\\n", "").replace("\\r", "")'
    )
    v = v.replace(
        'fun getGeminiKey(): String = prefs.getString(KEY_GEMINI, "") ?: ""',
        'fun getGeminiKey(): String = (prefs.getString(KEY_GEMINI, "") ?: "").trim().replace("\\n", "").replace("\\r", "")'
    )
    open(vp, "w", encoding="utf-8").write(v)
    print("patched VaultManager key trim")

# 2. GroqStreamer retry without tools on HTTP 400
gp = "app/src/main/java/com/smilespreader05/jarvis/GroqStreamer.kt"
g = open(gp, encoding="utf-8").read()

if "retryWithoutTools" not in g:
    old_fail = '''            if (!resp.isSuccessful) {
                val err = resp.body?.string().orEmpty()
                throw RuntimeException("Groq stream HTTP ${resp.code}: ${err.take(200)}")
            }'''
    new_fail = '''            if (!resp.isSuccessful) {
                val code = resp.code
                val err = resp.body?.string().orEmpty()
                if (code == 400 && tools != null) {
                    return streamChat(apiKey, model, messages, null, onSentence)
                }
                if (code == 400 && model == "llama-3.1-8b-instant") {
                    return streamChat(apiKey, "llama-3.3-70b-versatile", messages, null, onSentence)
                }
                throw RuntimeException("Groq stream HTTP $code: ${err.take(200)}")
            }'''
    if old_fail in g:
        g = g.replace(old_fail, new_fail)
        open(gp, "w", encoding="utf-8").write(g)
        print("patched GroqStreamer retryWithoutTools")
    else:
        print("WARN: GroqStreamer fail block not found")
