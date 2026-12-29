# 1. Battery-Aware note in VoiceOrchestrator
vo = "app/src/main/java/com/smilespreader05/jarvis/VoiceOrchestrator.kt"
s = open(vo, encoding="utf-8").read()
if "BatteryAwareManager" not in s:
    s = s.replace(
        "private val voiceLock = VoiceLockManager(context.applicationContext)",
        "private val voiceLock = VoiceLockManager(context.applicationContext)\n    private val batteryAware = BatteryAwareManager(context.applicationContext)"
    )
    s = s.replace(
        '        onLog("🎤 $text")',
        '''        onLog("🎤 $text")
        if (batteryAware.isLowPowerMode()) {
            onLog("🔋 Low battery (${batteryAware.currentBatteryPct()}%) — text/reflex mode advised")
        }'''
    )
    open(vo, "w", encoding="utf-8").write(s)
    print("patched VoiceOrchestrator battery-aware")

# 2. MainActivity: Camera Hand-Wave toggle + OTA Sync button
ma = "app/src/main/java/com/smilespreader05/jarvis/MainActivity.kt"
m = open(ma, encoding="utf-8").read()

if "CameraHandWaveTrigger" not in m:
    if "import androidx.compose.ui.platform.LocalLifecycleOwner" not in m:
        m = m.replace(
            "import androidx.compose.ui.platform.LocalContext",
            "import androidx.compose.ui.platform.LocalContext\nimport androidx.lifecycle.compose.LocalLifecycleOwner"
        )
    m = m.replace(
        "val scope = rememberCoroutineScope()",
        "val scope = rememberCoroutineScope()\n    val lifecycleOwner = LocalLifecycleOwner.current\n    var camWaveOn by remember { mutableStateOf(false) }\n    var camTrigger by remember { mutableStateOf<CameraHandWaveTrigger?>(null) }"
    )

    extra_row = '''            Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                OutlinedButton(onClick = {
                    if (camWaveOn) {
                        camTrigger?.stop()
                        camTrigger = null
                        camWaveOn = false
                        JarvisVoiceService.logState.value += "\\n📷 Camera Wave OFF"
                    } else {
                        if (!hasCamPermission(context)) {
                            JarvisVoiceService.logState.value += "\\nGrant Camera permission first via OCR button"
                        } else {
                            val t = CameraHandWaveTrigger(context) {
                                sendAction(JarvisVoiceService.ACTION_MIC)
                                JarvisVoiceService.logState.value += "\\n👋 Camera Wave detected — listening"
                            }
                            if (t.start(lifecycleOwner)) {
                                camTrigger = t
                                camWaveOn = true
                                JarvisVoiceService.logState.value += "\\n📷 Camera Wave ON (front cam)"
                            }
                        }
                    }
                }, modifier = Modifier.weight(1f)) { Text(if (camWaveOn) "CAM ON ●" else "CAM WAVE") }
                OutlinedButton(onClick = {
                    scope.launch(Dispatchers.IO) {
                        val res = OtaSkillEngine(context).syncPatch()
                        JarvisVoiceService.logState.value += "\\n$res"
                    }
                }, modifier = Modifier.weight(1f)) { Text("OTA SYNC") }
            }

'''
    marker = '''            Card(shape = RoundedCornerShape(12.dp), colors = CardDefaults.cardColors(containerColor = Color(0xFF111631))) {
                Column(Modifier.padding(10.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("Text Console"'''
    if marker in m:
        m = m.replace(marker, extra_row + marker)
    open(ma, "w", encoding="utf-8").write(m)
    print("patched MainActivity CameraWave + OTA")

# Add helper hasCamPermission to MainActivity.kt if missing
if "fun hasCamPermission" not in m:
    m = open(ma, encoding="utf-8").read()
    m = m.replace(
        "fun hasMicPermission(context: Context): Boolean =",
        "fun hasCamPermission(context: Context): Boolean =\n    ContextCompat.checkSelfPermission(context, Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED\n\nfun hasMicPermission(context: Context): Boolean ="
    )
    open(ma, "w", encoding="utf-8").write(m)
    print("added hasCamPermission")
