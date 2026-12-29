tail = '''
    private fun setupProximity() {
        val det = ProximityWaveDetector(this) {
            scope.launch {
                val intent = Intent(this@JarvisHudService, JarvisVoiceService::class.java)
                    .setAction(JarvisVoiceService.ACTION_MIC)
                try { ContextCompat.startForegroundService(this@JarvisHudService, intent) } catch (_: Exception) {}
                JarvisVoiceService.logState.value = "👋 Air-Wave gesture — listening"
                if (!expanded) togglePanel()
            }
        }
        if (det.start()) waveDetector = det
    }

    private fun observeVoiceState() {
        scope.launch {
            JarvisVoiceService.modeState.collectLatest { updateReactor() }
        }
        scope.launch {
            JarvisVoiceService.logState.collectLatest { updateReactor() }
        }
    }

    private fun updateReactor() {
        val log = JarvisVoiceService.logState.value
        val mode = JarvisVoiceService.modeState.value
        val state = when {
            log.contains("AEGIS") -> ArcReactorView.STATE_ALERT
            mode == "LIVE" || mode == "MANUAL" || mode == "WAKE" ||
                    log.contains("Thinking") -> ArcReactorView.STATE_ACTIVE
            else -> ArcReactorView.STATE_IDLE
        }
        reactor?.setReactorState(state)
    }

    @Composable
    private fun HudPanelContent() {
        val log by JarvisVoiceService.logState.collectAsState()
        val mode by JarvisVoiceService.modeState.collectAsState()
        var textInput by remember { mutableStateOf("") }

        fun fire(action: String, text: String? = null) {
            val i = Intent(this@JarvisHudService, JarvisVoiceService::class.java).setAction(action)
            if (text != null) i.putExtra("text", text)
            try { ContextCompat.startForegroundService(this@JarvisHudService, i) } catch (_: Exception) {}
        }

        MaterialTheme(
            colorScheme = darkColorScheme(
                primary = Color(0xFF00E5FF),
                background = Color(0xE6111631),
                surface = Color(0xF2111631)
            )
        ) {
            Card(modifier = Modifier.width(280.dp).padding(top = 6.dp)) {
                Column(
                    modifier = Modifier.padding(10.dp),
                    verticalArrangement = Arrangement.spacedBy(6.dp)
                ) {
                    Text("STARK HUD • $mode", color = Color(0xFF00E5FF))
                    Text(
                        log.takeLast(220),
                        color = Color(0xFFB2EBF2),
                        fontSize = 11.sp,
                        maxLines = 4
                    )
                    Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                        OutlinedTextField(
                            value = textInput,
                            onValueChange = { textInput = it },
                            modifier = Modifier.weight(1f),
                            singleLine = true,
                            label = { Text("Command", fontSize = 11.sp) }
                        )
                        Button(onClick = {
                            if (textInput.isNotBlank()) {
                                fire(JarvisVoiceService.ACTION_TEXT, textInput)
                                textInput = ""
                            }
                        }) { Text("GO") }
                    }
                    Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                        Button(onClick = { fire(JarvisVoiceService.ACTION_MIC) }, modifier = Modifier.weight(1f)) { Text("🎤") }
                        Button(onClick = {
                            fire(if (mode == "LIVE") JarvisVoiceService.ACTION_STOP else JarvisVoiceService.ACTION_LIVE)
                        }, modifier = Modifier.weight(1f)) { Text("LIVE") }
                        Button(onClick = {
                            fire(if (mode == "WAKE") JarvisVoiceService.ACTION_STOP else JarvisVoiceService.ACTION_WAKE)
                        }, modifier = Modifier.weight(1f)) { Text("WAKE") }
                    }
                    Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                        OutlinedButton(onClick = { fire(JarvisVoiceService.ACTION_MUTE) }, modifier = Modifier.weight(1f)) { Text("🔊") }
                        OutlinedButton(onClick = {
                            scope.launch {
                                JarvisVoiceService.logState.value += "\\nOTA syncing..."
                                val res = otaEngine.syncPatch()
                                JarvisVoiceService.logState.value += "\\n$res"
                            }
                        }, modifier = Modifier.weight(1f)) { Text("OTA") }
                        Button(
                            onClick = {
                                fire(JarvisVoiceService.ACTION_SHUTDOWN)
                                stopSelf()
                            },
                            modifier = Modifier.weight(1f)
                        ) { Text("🛑") }
                    }
                }
            }
        }
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int = START_STICKY

    override fun onDestroy() {
        try { waveDetector?.stop() } catch (_: Exception) {}
        try { rootLayout?.let { wm.removeView(it) } } catch (_: Exception) {}
        hudOwner.destroy()
        scope.cancel()
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null

    private fun createChannel() {
        val ch = NotificationChannel(CH_ID, "JARVIS HUD", NotificationManager.IMPORTANCE_LOW)
        getSystemService(NotificationManager::class.java).createNotificationChannel(ch)
    }

    private fun ensureForeground() {
        val openPi = PendingIntent.getActivity(
            this, 3, Intent(this, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE
        )
        val notif: Notification = NotificationCompat.Builder(this, CH_ID)
            .setContentTitle("JARVIS HUD Active")
            .setContentText("Arc Reactor floating overlay")
            .setSmallIcon(android.R.drawable.ic_menu_compass)
            .setOngoing(true)
            .setContentIntent(openPi)
            .build()
        if (Build.VERSION.SDK_INT >= 34) {
            startForeground(NOTIF_ID, notif, ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE)
        } else {
            startForeground(NOTIF_ID, notif)
        }
    }

    private class HudLifecycleOwner : LifecycleOwner, ViewModelStoreOwner, SavedStateRegistryOwner {
        private val registry = LifecycleRegistry(this)
        private val store = ViewModelStore()
        private val controller = SavedStateRegistryController.create(this)

        init {
            controller.performAttach()
            controller.performRestore(null)
            registry.currentState = Lifecycle.State.RESUMED
        }
        override val lifecycle: Lifecycle get() = registry
        override val viewModelStore: ViewModelStore get() = store
        override val savedStateRegistry: SavedStateRegistry get() = controller.savedStateRegistry
        fun destroy() {
            registry.currentState = Lifecycle.State.DESTROYED
            store.clear()
        }
    }
}
'''
with open("app/src/main/java/com/smilespreader05/jarvis/JarvisHudService.kt", "a", encoding="utf-8") as f:
    f.write(tail)
print("appended JarvisHudService.kt part 2")
