package com.smilespreader05.jarvis

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.os.Build
import android.os.IBinder
import androidx.core.app.NotificationCompat
import kotlinx.coroutines.flow.MutableStateFlow

class JarvisVoiceService : Service() {

    companion object {
        const val CHANNEL_ID = "jarvis_voice_v1"
        const val NOTIF_ID = 7001
        const val ACTION_MIC = "com.smilespreader05.jarvis.ACTION_MIC"
        const val ACTION_LIVE = "com.smilespreader05.jarvis.ACTION_LIVE"
        const val ACTION_WAKE = "com.smilespreader05.jarvis.ACTION_WAKE"
        const val ACTION_STOP = "com.smilespreader05.jarvis.ACTION_STOP"
        const val ACTION_MUTE = "com.smilespreader05.jarvis.ACTION_MUTE"
        const val ACTION_TEXT = "com.smilespreader05.jarvis.ACTION_TEXT"
        const val ACTION_SHUTDOWN = "com.smilespreader05.jarvis.ACTION_SHUTDOWN"
        const val ACTION_AEGIS_ALERT = "com.smilespreader05.jarvis.ACTION_AEGIS_ALERT"

        val logState = MutableStateFlow("STARK OMNI-CORE V5.0 — Voice Engine Ready")
        val modeState = MutableStateFlow("IDLE")
        val mutedState = MutableStateFlow(false)

        fun resetStates() {
            modeState.value = "IDLE"
            mutedState.value = false
        }
    }

    private lateinit var orchestrator: VoiceOrchestrator
    private var fgStarted = false

    override fun onCreate() {
        super.onCreate()
        val vault = VaultManager(this)
        val reflex = ReflexBrain(this)
        val neural = NeuralBrain(vault, reflex.hardware)
        val streamer = NeuralStreamer(vault, ToolExecutor(reflex.hardware))
        orchestrator = VoiceOrchestrator(this, reflex, neural, streamer) { msg ->
            val prev = logState.value
            logState.value = (if (prev.isBlank()) msg else "$prev\n$msg").takeLast(1500)
            modeState.value = orchestrator.modeLabel()
        }
        createChannel()
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        try {
            ensureForeground()
        } catch (e: Exception) {
            logState.value = "Foreground start failed: ${e.message}"
            stopSelf()
            return START_NOT_STICKY
        }
        when (intent?.action) {
            ACTION_MIC -> orchestrator.startManualMic()
            ACTION_LIVE -> orchestrator.startLive()
            ACTION_WAKE -> orchestrator.startWake()
            ACTION_STOP -> orchestrator.stopAll()
            ACTION_MUTE -> mutedState.value = orchestrator.toggleMute()
            ACTION_TEXT -> intent?.getStringExtra("text")?.let { orchestrator.processExternalText(it) }
            ACTION_AEGIS_ALERT -> {
                val alert = intent?.getStringExtra("alert") ?: "Security alert detected"
                orchestrator.speakAlert(alert)
                modeState.value = "ALERT"
                return START_STICKY
            }
            ACTION_SHUTDOWN -> {
                orchestrator.shutdownAll()
                modeState.value = "IDLE"
                stopSelf()
                return START_NOT_STICKY
            }
        }
        modeState.value = orchestrator.modeLabel()
        return START_STICKY
    }

    override fun onDestroy() {
        try { orchestrator.shutdownAll() } catch (_: Exception) {}
        modeState.value = "IDLE"
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null

    private fun ensureForeground() {
        if (fgStarted) return
        val notif = buildNotification()
        if (Build.VERSION.SDK_INT >= 29) {
            startForeground(NOTIF_ID, notif, ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE)
        } else {
            startForeground(NOTIF_ID, notif)
        }
        fgStarted = true
    }

    private fun createChannel() {
        val ch = NotificationChannel(CHANNEL_ID, "JARVIS Voice", NotificationManager.IMPORTANCE_LOW)
        ch.description = "JARVIS voice engine"
        val nm = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        nm.createNotificationChannel(ch)
    }

    private fun buildNotification(): Notification {
        val openPi = PendingIntent.getActivity(
            this, 1, Intent(this, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE
        )
        val stopIntent = Intent(this, JarvisVoiceService::class.java).setAction(ACTION_SHUTDOWN)
        val stopPi = PendingIntent.getService(this, 2, stopIntent, PendingIntent.FLAG_IMMUTABLE)
        return NotificationCompat.Builder(this, CHANNEL_ID)
            .setContentTitle("JARVIS Online")
            .setContentText("Voice engine active — tap to open")
            .setSmallIcon(android.R.drawable.ic_btn_speak_now)
            .setOngoing(true)
            .setContentIntent(openPi)
            .addAction(0, "SHUTDOWN", stopPi)
            .build()
    }
}
