vo = "app/src/main/java/com/smilespreader05/jarvis/VoiceOrchestrator.kt"
s = open(vo, encoding="utf-8").read()
if "VoiceLockManager" not in s:
    s = s.replace(
        "private val history = mutableListOf<Pair<String, String>>()",
        "private val history = mutableListOf<Pair<String, String>>()\n    private val voiceLock = VoiceLockManager(context.applicationContext)"
    )
    s = s.replace(
        "private fun handleCommand(raw: String) {\n        val text = raw.trim()",
        '''private fun handleCommand(raw: String) {
        val original = raw.trim()
        if (original.isEmpty()) return
        if (voiceLock.isEnabled() && !voiceLock.verify(original)) {
            onLog("🔒 Voice Lock: passphrase required")
            onLog("🔒 Voice Lock: '${original.take(40)}' ignored")
            onSpeechFullyDone()
            return
        }
        val text = voiceLock.stripPassphrase(original).ifBlank { original }'''
    )
    open(vo, "w", encoding="utf-8").write(s)
    print("patched VoiceOrchestrator VoiceLock")

ma = "app/src/main/java/com/smilespreader05/jarvis/MainActivity.kt"
m = open(ma, encoding="utf-8").read()
if "TERMUX" not in m:
    m = m.replace(
        'Button(onClick = {\n                    context.startActivity(Intent(context, OcrActivity::class.java))\n                }, modifier = Modifier.weight(1f)) { Text("OCR") }',
        '''Button(onClick = {
                    context.startActivity(Intent(context, OcrActivity::class.java))
                }, modifier = Modifier.weight(1f)) { Text("OCR") }
                OutlinedButton(onClick = {
                    val res = TermuxBridge.runCommand(context, "echo JARVIS_TERMUX_OK")
                    JarvisVoiceService.logState.value += "\\n$res"
                }, modifier = Modifier.weight(1f)) { Text("TERMUX") }'''
    )
    open(ma, "w", encoding="utf-8").write(m)
    print("patched MainActivity TERMUX button")
