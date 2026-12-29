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
import android.view.Gravity
import android.view.MotionEvent
import android.view.View
import android.view.ViewConfiguration
import android.view.WindowManager
import android.widget.LinearLayout
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.ComposeView
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.app.NotificationCompat
import androidx.core.content.ContextCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleOwner
import androidx.lifecycle.LifecycleRegistry
import androidx.lifecycle.ViewModelStore
import androidx.lifecycle.ViewModelStoreOwner
import androidx.lifecycle.setViewTreeLifecycleOwner
import androidx.lifecycle.setViewTreeViewModelStoreOwner
import androidx.savedstate.SavedStateRegistry
import androidx.savedstate.SavedStateRegistryController
import androidx.savedstate.SavedStateRegistryOwner
import androidx.savedstate.setViewTreeSavedStateRegistryOwner
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.flow.collectLatest
import kotlinx.coroutines.launch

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
        if (!android.provider.Settings.canDrawOverlays(this)) {
            android.util.Log.e("JarvisHud", "Overlay permission missing, stopping service")
            stopSelf()
            return
        }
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
        container.addView(reactorView, LinearLayout.LayoutParams(size, size))

        val cv = ComposeView(this).apply {
            visibility = View.GONE
            setViewTreeLifecycleOwner(hudOwner)
            setViewTreeSavedStateRegistryOwner(hudOwner)
            setViewTreeViewModelStoreOwner(hudOwner)
        }
        container.addView(
            cv,
            LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.WRAP_CONTENT,
                LinearLayout.LayoutParams.WRAP_CONTENT
            )
        )

        val density = resources.displayMetrics.density
        val wlp = WindowManager.LayoutParams(
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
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
                    wlp.x = startX + (ev.rawX - downX).toInt()
                    wlp.y = startY + (ev.rawY - downY).toInt()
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
        try {
            wm.addView(container, wlp)
        } catch (e: Exception) {
            android.util.Log.e("JarvisHud", "addView failed: ${e.message}")
            stopSelf()
        }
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
                                JarvisVoiceService.logState.value += "\nOTA syncing..."
                                val res = otaEngine.syncPatch()
                                JarvisVoiceService.logState.value += "\n$res"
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
