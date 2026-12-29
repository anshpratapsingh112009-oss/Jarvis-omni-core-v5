vo = "app/src/main/java/com/smilespreader05/jarvis/VoiceOrchestrator.kt"
s = open(vo, encoding="utf-8").read()

# 1. Clean startManualMic: stop previous mode first + friendly error
old_manual = '''    fun startManualMic() {
        if (!recog.isAvailable()) { onLog("SpeechRecognizer unavailable"); return }
        liveEnabled = false
        wakeEnabled = false
        recog.startManual({ t -> if (t.isNotBlank()) handleCommand(t) },
            onError = { e -> onLog("Mic error: $e") })
        onLog("🎤 Listening (manual)...")
    }'''

new_manual = '''    fun startManualMic() {
        if (!recog.isAvailable()) { onLog("SpeechRecognizer unavailable"); return }
        liveEnabled = false
        wakeEnabled = false
        recog.stop()
        recog.startManual(
            onFinal = { t -> if (t.isNotBlank()) handleCommand(t) },
            onError = { e ->
                if (e == -1 || e == 7 || e == 6) {
                    onLog("🎤 Kuch sunai nahi diya — dobara MIC dabayein")
                } else {
                    onLog("Mic error: $e")
                }
            }
        )
        onLog("🎤 Listening (manual)...")
    }'''

if old_manual in s:
    s = s.replace(old_manual, new_manual)
    print("patched startManualMic")
else:
    print("WARN: startManualMic exact block not found")

# 2. startLive / startWake: call recog.stop() first to avoid overlap
s = s.replace(
    '    fun startLive() {\n        wakeEnabled = false\n        liveEnabled = true',
    '    fun startLive() {\n        wakeEnabled = false\n        liveEnabled = true\n        recog.stop()'
)
s = s.replace(
    '    fun startWake() {\n        liveEnabled = false\n        wakeEnabled = true',
    '    fun startWake() {\n        liveEnabled = false\n        wakeEnabled = true\n        recog.stop()'
)

# 3. Suppress ERROR_NO_MATCH (7) and SPEECH_TIMEOUT (6) spam in listenWake
s = s.replace(
    'onLog("Mic error: $err")',
    'if (err != 6 && err != 7 && err != -1) onLog("Mic error: $err")'
)

open(vo, "w", encoding="utf-8").write(s)
print("patched VoiceOrchestrator.kt")
