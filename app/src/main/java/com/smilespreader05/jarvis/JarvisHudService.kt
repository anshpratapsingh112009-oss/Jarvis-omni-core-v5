package com.smilespreader05.jarvis

import android.annotation.SuppressLint
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.graphics.PixelFormat
import android.os.Build
import android.os.IBinder
import android.view.*
import android.widget.LinearLayout
import androidx.compose.ui.platform.ComposeView
import androidx.core.app.NotificationCompat
import androidx.core.content.ContextCompat
import androidx.lifecycle.*
import androidx.savedstate.SavedStateRegistry
import androidx.savedstate.SavedStateRegistryController
import androidx.savedstate.SavedStateRegistryOwner
import androidx.savedstate.setViewTreeSavedStateRegistryOwner
import kotlinx.coroutines.*
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.runtime.collectAsState
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.flow.collectLatest

class JarvisHudService : Service() {

    companion object {
        private const val CH_ID = "jarvis_hud_v1"
        private const val NOTIF_ID = 7002
    }

    private lateinit var wm: WindowManager
    private var rootLayout: LinearLayout? = null
    private var reactor: ArcReactorView? = null
    private var composeView: ComposeView? = null
    private var params: WindowManager.LayoutParams? = null
    private var waveDetector: ProximityWaveDetector? = null
    private var expanded = false

    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main.immediate)
    private val otaEngine by lazy { OtaSkillEngine(this) }
    private val hudOwner = HudLifecycleOwner()

    override fun onCreate() {
        super.onCreate()
        wm = getSystemService(Context.WINDOW_SERVICE) as WindowManager
        createChannel()
        ensureForeground()
        attachOverlay()
        setupProximity()
        observeVoiceState()
    }

    @SuppressLint("ClickableViewAccessibility")
    private fun attachOverlay() {
        val container = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER_HORIZONTAL
        }
        val reactorView = ArcReactorView(this)
        val size = (76 * resources.displayMetrics.density).toInt()
        val lpReactor = LinearLayout.LayoutParams(size, size)
        container.addView(reactorView, lpReactor)

        val cv = ComposeView(this).apply {
            visibility = View.GONE
            setViewTreeLifecycleOwner(hudOwner)
            setViewTreeSavedStateRegistryOwner(hudOwner)
            setViewTreeViewModelStoreOwner(hudOwner)
        }
        container.addView(cv, LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.WRAP_CONTENT,
            LinearLayout.LayoutParams.WRAP_CONTENT
        ))

        val density = resources.displayMetrics.density
        val wlp = WindowManager.LayoutParams(
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.WRAP_CONTENT,
            if (Build.VERSION.SDK_INT >= 26)
                WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY
            else
                @Suppress("DEPRECATION") WindowManager.LayoutParams.TYPE_PHONE,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or
                    WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS,
            PixelFormat.TRANSLUCENT
        ).apply {
            gravity = Gravity.TOP or Gravity.START
            x = (16 * density).toInt()
            y = (160 * density).toInt()
        }

        var downX = 0f
        var downY = 0f
        var startX = 0
        var startY = 0
        val slop = ViewConfiguration.get(this).scaledTouchSlop

        reactorView.setOnTouchListener { _, ev ->
            when (ev.actionMasked) {
                MotionEvent.ACTION_DOWN -> {
                    downX = ev.rawX; downY = ev.rawY
                    startX = wlp.x; startY = wlp.y
                    true
                }
                MotionEvent.ACTION_MOVE -> {
                    val dx = ev.rawX - downX
                    val dy = ev.rawY - downY
                    wlp.x = startX + dx.toInt()
                    wlp.y = startY + dy.toInt()
                    try { wm.updateViewLayout(container, wlp) } catch (_: Exception) {}
                    true
                }
                MotionEvent.ACTION_UP -> {
                    val dist = Math.hypot((ev.rawX - downX).toDouble(), (ev.rawY - downY).toDouble())
                    if (dist < slop) togglePanel()
                    true
                }
                else -> false
            }
        }

        rootLayout = container
        reactor = reactorView
        composeView = cv
        params = wlp
        cv.setContent { HudPanelContent() }
        try { wm.addView(container, wlp) } catch (_: Exception) {}
    }

    private fun togglePanel() {
        expanded = !expanded
        composeView?.visibility = if (expanded) View.VISIBLE else View.GONE
        params?.let { p ->
            if (expanded) p.flags = p.flags and WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE.inv()
            else p.flags = p.flags or WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE
            try { rootLayout?.let { wm.updateViewLayout(it, p) } } catch (_: Exception) {}
        }
    }

    private fun setupProximity() {
        val det = ProximityWaveDetector(this) {
            scope.launch {
                val intent = Intent(this@JarvisHudService, JarvisVoiceService::class.java)
                    .setAction(JarvisVoiceService.ACTION_MIC)
                try { ContextCompat.startForegroundService(this@JarvisHudService, intent) } catch (_: Exception) {}
                JarvisVoiceService.logState.value = "👋 Air-Wave gesture detected — listening"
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

    @androidx.compose.runtime.Composable
    private fun HudPanelContent() {
        val log by JarvisVoiceService.logState.collectAsState()
        val mode by JarvisVoiceService.modeState.collectAsState()
        var textInput by androidx.compose.runtime.remember { androidx.compose.runtime.mutableStateOf("") }

        fun fire(action: String, text: String? = null) {
            val i = Intent(this, JarvisVoiceService::class.java).setAction(action)
            if (text != null) i.putExtra("text", text)
            try { ContextCompat.startForegroundService(this, i) } catch (_: Exception) {}
        }

        androidx.compose.material3.MaterialTheme(
            colorScheme = androidx.compose.material3.darkColorScheme(
                primary = androidx.compose.ui.graphics.Color(0xFF00E5FF),
                background = androidx.compose.ui.graphics.Color(0xE6111631),
                surface = androidx.compose.ui.graphics.Color(0xF2111631)
            )
        ) {
            androidx.compose.material3.Card(
                modifier = androidx.compose.ui.Modifier
                    .width(280.dp)
                    .padding(top = 6.dp)
            ) {
                androidx.compose.foundation.layout.Column(
                    modifier = androidx.compose.ui.Modifier.padding(10.dp),
                    verticalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(6.dp)
                ) {
                    androidx.compose.material3.Text("STARK HUD • $mode", color = androidx.compose.ui.graphics.Color(0xFF00E5FF))
                    androidx.compose.material3.Text(
                        log.takeLast(220),
                        color = androidx.compose.ui.graphics.Color(0xFFB2EBF2),
                        fontSize = 11.sp,
                        maxLines = 4
                    )
                    androidx.compose.foundation.layout.Row(horizontalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(4.dp)) {
                        androidx.compose.material3.OutlinedTextField(
                            value = textInput,
                            onValueChange = { textInput = it },
                            modifier = androidx.compose.ui.Modifier.weight(1f),
                            singleLine = true,
                            label = { androidx.compose.material3.Text("Command", fontSize = 11.sp) }
                        )
                        androidx.compose.material3.Button(onClick = {
                            if (textInput.isNotBlank()) { fire(JarvisVoiceService.ACTION_TEXT, textInput); textInput = "" }
                        }) { androidx.compose.material3.Text("GO") }
                    }
                    androidx.compose.foundation.layout.Row(horizontalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(4.dp)) {
                        androidx.compose.material3.Button(onClick = { fire(JarvisVoiceService.ACTION_MIC) }, modifier = androidx.compose.ui.Modifier.weight(1f)) { androidx.compose.material3.Text("🎤") }
                        androidx.compose.material3.Button(onClick = { fire(if (mode == "LIVE") JarvisVoiceService.ACTION_STOP else JarvisVoiceService.ACTION_LIVE) }, modifier = androidx.compose.ui.Modifier.weight(1f)) { androidx.compose.material3.Text("LIVE") }
                        androidx.compose.material3.Button(onClick = { fire(if (mode == "WAKE") JarvisVoiceService.ACTION_STOP else JarvisVoiceService.ACTION_WAKE) }, modifier = androidx.compose.ui.Modifier.weight(1f)) { androidx.compose.material3.Text("WAKE") }
                    }
                    androidx.compose.foundation.layout.Row(horizontalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(4.dp)) {
                        androidx.compose.material3.OutlinedButton(onClick = { fire(JarvisVoiceService.ACTION_MUTE) }, modifier = androidx.compose.ui.Modifier.weight(1f)) { androidx.compose.material3.Text("🔊") }
                        androidx.compose.material3.OutlinedButton(onClick = {
                            scope.launch {
                                JarvisVoiceService.logState.value += "\nOTA syncing..."
                                val res = otaEngine.syncPatch()
                                JarvisVoiceService.logState.value += "\n$res"
                            }
                        }, modifier = androidx.compose.ui.Modifier.weight(1f)) { androidx.compose.material3.Text("OTA") }
                        androidx.compose.material3.Button(
                            onClick = {
                                scope.launch {
                                    fire(JarvisVoiceService.ACTION_SHUTDOWN)
                                    stopSelf()
                                }
                            },
                            modifier = androidx.compose.ui.Modifier.weight(1f)
                        ) { androidx.compose.material3.Text("🛑") }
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
        val openPi = PendingIntent.getActivity(this, 3, Intent(this, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE)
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
