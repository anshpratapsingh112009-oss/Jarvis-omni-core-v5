content = '''package com.smilespreader05.jarvis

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
'''
with open("app/src/main/java/com/smilespreader05/jarvis/JarvisHudService.kt", "w", encoding="utf-8") as f:
    f.write(content)
print("wrote JarvisHudService.kt part 1")
