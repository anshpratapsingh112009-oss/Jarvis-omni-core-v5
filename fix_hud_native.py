content = r'''package com.smilespreader05.jarvis

import android.annotation.SuppressLint
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.graphics.Color
import android.graphics.PixelFormat
import android.graphics.drawable.GradientDrawable
import android.os.Build
import android.os.IBinder
import android.provider.Settings
import android.text.InputType
import android.util.TypedValue
import android.view.Gravity
import android.view.MotionEvent
import android.view.View
import android.view.ViewConfiguration
import android.view.WindowManager
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.TextView
import androidx.core.app.NotificationCompat
import androidx.core.content.ContextCompat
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
    private var root: LinearLayout? = null
    private var reactor: ArcReactorView? = null
    private var panel: LinearLayout? = null
    private var logView: TextView? = null
    private var modeView: TextView? = null
    private var input: EditText? = null
    private var params: WindowManager.LayoutParams? = null
    private var waveDetector: ProximityWaveDetector? = null
    private var expanded = false

    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main.immediate)
    private val otaEngine by lazy { OtaSkillEngine(this) }

    override fun onCreate() {
        super.onCreate()
        if (!Settings.canDrawOverlays(this)) {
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

    private fun dp(v: Int): Int =
        TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v.toFloat(), resources.displayMetrics).toInt()

    private fun bg(colorStr: String, radiusDp: Int = 12): GradientDrawable {
        return GradientDrawable().apply {
            shape = GradientDrawable.RECTANGLE
            setColor(Color.parseColor(colorStr))
            cornerRadius = dp(radiusDp).toFloat()
            setStroke(dp(1), Color.parseColor("#6600E5FF"))
        }
    }

    private fun makeBtn(label: String, color: String): Button {
        return Button(this).apply {
            text = label
            textSize = 11f
            setTextColor(Color.WHITE)
            background = bg(color, 8)
            isAllCaps = false
            minHeight = 0
            minimumHeight = 0
            setPadding(dp(10), dp(6), dp(10), dp(6))
        }
    }

    @SuppressLint("ClickableViewAccessibility")
    private fun attachOverlay() {
        val container = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER_HORIZONTAL
        }

        val reactorView = ArcReactorView(this)
        val sz = dp(76)
        container.addView(reactorView, LinearLayout.LayoutParams(sz, sz))

        val pnl = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            background = bg("#EE111631", 14)
            setPadding(dp(10), dp(10), dp(10), dp(10))
            visibility = View.GONE
        }
        val pWidth = dp(270)
        val pLp = LinearLayout.LayoutParams(pWidth, LinearLayout.LayoutParams.WRAP_CONTENT).apply {
            topMargin = dp(6)
        }

        val header = TextView(this).apply {
            text = "STARK HUD • IDLE"
            setTextColor(Color.parseColor("#00E5FF"))
            textSize = 13f
        }
        modeView = header
        pnl.addView(header)

        val logTv = TextView(this).apply {
            text = "Voice Engine Ready"
            setTextColor(Color.parseColor("#B2EBF2"))
            textSize = 11f
            maxLines = 4
            setPadding(0, dp(4), 0, dp(4))
        }
        logView = logTv
        pnl.addView(logTv)

        val rowInput = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
        }
        val et = EditText(this).apply {
            hint = "Command..."
            setHintTextColor(Color.parseColor("#607D8B"))
            setTextColor(Color.WHITE)
            textSize = 12f
            inputType = InputType.TYPE_CLASS_TEXT
            background = bg("#FF0A0E27", 8)
            setPadding(dp(8), dp(6), dp(8), dp(6))
        }
        input = et
        rowInput.addView(et, LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f))
        val goBtn = makeBtn("GO", "#00838F")
        goBtn.setOnClickListener {
            val txt = et.text?.toString()?.trim().orEmpty()
            if (txt.isNotEmpty()) {
                fire(JarvisVoiceService.ACTION_TEXT, txt)
                et.setText("")
            }
        }
        rowInput.addView(goBtn, LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.WRAP_CONTENT, LinearLayout.LayoutParams.WRAP_CONTENT
        ).apply { leftMargin = dp(4) })
        pnl.addView(rowInput)

        val row1 = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        val micB = makeBtn("🎤", "#00838F").apply { setOnClickListener { fire(JarvisVoiceService.ACTION_MIC) } }
        val liveB = makeBtn("LIVE", "#1565C0").apply {
            setOnClickListener {
                val m = JarvisVoiceService.modeState.value
                fire(if (m == "LIVE") JarvisVoiceService.ACTION_STOP else JarvisVoiceService.ACTION_LIVE)
            }
        }
        val wakeB = makeBtn("WAKE", "#455A64").apply {
            setOnClickListener {
                val m = JarvisVoiceService.modeState.value
                fire(if (m == "WAKE") JarvisVoiceService.ACTION_STOP else JarvisVoiceService.ACTION_WAKE)
            }
        }
        row1.addView(micB, LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f))
        row1.addView(liveB, LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f))
        row1.addView(wakeB, LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f))
        pnl.addView(row1)

        val row2 = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        val muteB = makeBtn("🔊", "#37474F").apply { setOnClickListener { fire(JarvisVoiceService.ACTION_MUTE) } }
        val otaB = makeBtn("OTA", "#37474F").apply {
            setOnClickListener {
                JarvisVoiceService.logState.value += "\nOTA syncing..."
                scope.launch(Dispatchers.IO) {
                    val res = otaEngine.syncPatch()
                    JarvisVoiceService.logState.value += "\n$res"
                }
            }
        }
        val offB = makeBtn("🛑", "#C62828").apply {
            setOnClickListener {
                fire(JarvisVoiceService.ACTION_SHUTDOWN)
                stopSelf()
            }
        }
        row2.addView(muteB, LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f))
        row2.addView(otaB, LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f))
        row2.addView(offB, LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f))
        pnl.addView(row2)

        container.addView(pnl, pLp)

        val wlp = WindowManager.LayoutParams(
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or
                    WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS,
            PixelFormat.TRANSLUCENT
        ).apply {
            gravity = Gravity.TOP or Gravity.START
            x = dp(12)
            y = dp(140)
            token = null
        }

        var downX = 0f; var downY = 0f; var startX = 0; var startY = 0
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

        root = container; reactor = reactorView; panel = pnl; params = wlp
        try {
            wm.addView(container, wlp)
        } catch (_: Exception) {
            stopSelf()
        }
    }

    private fun togglePanel() {
        expanded = !expanded
        panel?.visibility = if (expanded) View.VISIBLE else View.GONE
        params?.let { p ->
            if (expanded) p.flags = p.flags and WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE.inv()
            else p.flags = p.flags or WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE
            try { root?.let { wm.updateViewLayout(it, p) } } catch (_: Exception) {}
        }
    }

    private fun fire(action: String, text: String? = null) {
        val i = Intent(this, JarvisVoiceService::class.java).setAction(action)
        if (text != null) i.putExtra("text", text)
        try { ContextCompat.startForegroundService(this, i) } catch (_: Exception) {}
    }

    private fun setupProximity() {
        val det = ProximityWaveDetector(this) {
            scope.launch {
                fire(JarvisVoiceService.ACTION_MIC)
                JarvisVoiceService.logState.value = (JarvisVoiceService.logState.value + "\n👋 Air-Wave — listening").takeLast(1500)
                if (!expanded) togglePanel()
            }
        }
        if (det.start()) waveDetector = det
    }

    private fun observeVoiceState() {
        scope.launch {
            JarvisVoiceService.logState.collectLatest {
                logView?.text = it.takeLast(220)
                updateReactor()
            }
        }
        scope.launch {
            JarvisVoiceService.modeState.collectLatest {
                modeView?.text = "STARK HUD • $it"
                updateReactor()
            }
        }
    }

    private fun updateReactor() {
        val log = JarvisVoiceService.logState.value
        val mode = JarvisVoiceService.modeState.value
        val st = when {
            log.contains("AEGIS") -> ArcReactorView.STATE_ALERT
            mode == "LIVE" || mode == "MANUAL" || mode == "WAKE" || log.contains("Thinking") -> ArcReactorView.STATE_ACTIVE
            else -> ArcReactorView.STATE_IDLE
        }
        reactor?.setReactorState(st)
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int = START_NOT_STICKY

    override fun onDestroy() {
        try { waveDetector?.stop() } catch (_: Exception) {}
        try { root?.let { wm.removeView(it) } } catch (_: Exception) {}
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
            .setContentText("Arc Reactor overlay")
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
}
'''
open("app/src/main/java/com/smilespreader05/jarvis/JarvisHudService.kt", "w", encoding="utf-8").write(content)
print("rewrote JarvisHudService native")
