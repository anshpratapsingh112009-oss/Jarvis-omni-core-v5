vo = "app/src/main/java/com/smilespreader05/jarvis/VoiceOrchestrator.kt"
with open(vo, "r", encoding="utf-8") as f:
    s = f.read()
if "fun speakAlert" not in s:
    s = s.replace("    fun shutdownAll() {",
'''    fun speakAlert(message: String) {
        onLog("🚨 $message")
        pendingTts.incrementAndGet()
        tts.speak(message, flush = true)
    }

    fun shutdownAll() {''')
    with open(vo, "w", encoding="utf-8") as f:
        f.write(s)
    print("patched VoiceOrchestrator.speakAlert")
else:
    print("VoiceOrchestrator already has speakAlert")

vs = "app/src/main/java/com/smilespreader05/jarvis/JarvisVoiceService.kt"
with open(vs, "r", encoding="utf-8") as f:
    s = f.read()
if "ACTION_AEGIS_ALERT" not in s:
    s = s.replace(
        '        const val ACTION_SHUTDOWN = "com.smilespreader05.jarvis.ACTION_SHUTDOWN"',
        '        const val ACTION_SHUTDOWN = "com.smilespreader05.jarvis.ACTION_SHUTDOWN"\n        const val ACTION_AEGIS_ALERT = "com.smilespreader05.jarvis.ACTION_AEGIS_ALERT"'
    )
    s = s.replace(
        '            ACTION_SHUTDOWN -> {',
'''            ACTION_AEGIS_ALERT -> {
                val alert = intent?.getStringExtra("alert") ?: "Security alert detected"
                orchestrator.speakAlert(alert)
                modeState.value = "ALERT"
                return START_STICKY
            }
            ACTION_SHUTDOWN -> {'''
    )
    with open(vs, "w", encoding="utf-8") as f:
        f.write(s)
    print("patched JarvisVoiceService with AEGIS_ALERT")
else:
    print("JarvisVoiceService already has AEGIS_ALERT")
