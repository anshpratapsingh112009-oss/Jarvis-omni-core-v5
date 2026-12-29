content = '''package com.smilespreader05.jarvis

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Intent
import android.os.Build
import android.service.notification.NotificationListenerService
import android.service.notification.StatusBarNotification
import androidx.core.app.NotificationCompat
import androidx.core.content.ContextCompat

class JarvisNotificationListener : NotificationListenerService() {
    companion object {
        private const val CH_ID = "jarvis_aegis_v1"
        private const val NOTIF_ID = 7003
        @Volatile var connected: Boolean = false
            private set
    }

    private var lastHash = ""
    private var lastTime = 0L

    override fun onListenerConnected() {
        super.onListenerConnected()
        connected = true
        JarvisVoiceService.logState.value += "\\n🛡️ Aegis Notification Guardian ON"
        ensureChannel()
    }

    override fun onListenerDisconnected() {
        connected = false
        super.onListenerDisconnected()
    }

    override fun onNotificationPosted(sbn: StatusBarNotification) {
        val n = sbn.notification ?: return
        val pkg = sbn.packageName ?: return
        if (pkg == packageName) return
        if (!isMonitored(pkg)) return
        val extras = n.extras ?: return
        val title = extras.getCharSequence(Notification.EXTRA_TITLE)?.toString().orEmpty()
        val text = extras.getCharSequence(Notification.EXTRA_TEXT)?.toString().orEmpty()
        val big = extras.getCharSequence(Notification.EXTRA_BIG_TEXT)?.toString().orEmpty()
        val lines = extras.getCharSequenceArray(Notification.EXTRA_TEXT_LINES)
            ?.joinToString(" ") { it.toString() }.orEmpty()
        val full = listOf(title, text, big, lines).filter { it.isNotBlank() }.joinToString(" | ")
        if (full.isBlank()) return
        val verdict = analyze(full)
        if (!verdict.first) return
        val hash = (title + full).hashCode().toString()
        val now = System.currentTimeMillis()
        if (hash == lastHash && now - lastTime < 30000L) return
        lastHash = hash
        lastTime = now
        val alert = "AEGIS ALERT: ${verdict.second}. From: ${title.ifBlank { pkg }}"
        JarvisVoiceService.logState.value = (JarvisVoiceService.logState.value + "\\n🚨 $alert").takeLast(1500)
        try {
            val i = Intent(this, JarvisVoiceService::class.java)
                .setAction(JarvisVoiceService.ACTION_AEGIS_ALERT)
                .putExtra("alert", alert)
            ContextCompat.startForegroundService(this, i)
        } catch (_: Exception) {}
        postAlertNotification(alert)
    }
'''
with open("app/src/main/java/com/smilespreader05/jarvis/JarvisNotificationListener.kt", "w", encoding="utf-8") as f:
    f.write(content)
print("wrote JarvisNotificationListener.kt part 1")
