package com.smilespreader05.jarvis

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
        JarvisVoiceService.logState.value += "\n🛡️ Aegis Notification Guardian ON"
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
        JarvisVoiceService.logState.value = (JarvisVoiceService.logState.value + "\n🚨 $alert").takeLast(1500)
        try {
            val i = Intent(this, JarvisVoiceService::class.java)
                .setAction(JarvisVoiceService.ACTION_AEGIS_ALERT)
                .putExtra("alert", alert)
            ContextCompat.startForegroundService(this, i)
        } catch (_: Exception) {}
        postAlertNotification(alert)
    }

    private fun isMonitored(pkg: String): Boolean {
        val p = pkg.lowercase()
        return p.contains("whatsapp") || p.contains("messaging") || p.contains("mms") ||
                p.contains("sms") || p.contains("telegram") || p.contains("messenger")
    }

    private fun analyze(text: String): Pair<Boolean, String> {
        val lower = text.lowercase()
        val urlRegex = Regex("""https?://\S+|www\.\S+|\b[\w.-]+\.(?:apk|xyz|top|club|link|site|online)\b""", RegexOption.IGNORE_CASE)
        val urls = urlRegex.findAll(text).map { it.value }.toList()
        val badUrl = urls.firstOrNull { AegisGuard.inspectUrl(it).blocked }
        val hasApk = lower.contains(".apk") || urls.any { it.lowercase().contains(".apk") }
        if (badUrl != null) return true to "Phishing/malicious link (${AegisGuard.inspectUrl(badUrl).reason})"
        if (hasApk) return true to "APK link in message — possible malware"
        val scamWords = listOf("kyc", "pan card", "bank blocked", "account blocked", "lottery", "prize", "claim", "lucky draw", "free recharge", "loan approved", "urgent")
        val hasScam = scamWords.any { lower.contains(it) }
        val urgency = urls.isNotEmpty() || lower.contains("click") || lower.contains("link") || lower.contains("urgent") || lower.contains("update")
        if (hasScam && urgency) return true to "Fraud keywords detected with link/urgency"
        if (lower.contains("lottery") || lower.contains("lucky draw") || lower.contains("free recharge")) {
            return true to "Lottery/recharge scam pattern"
        }
        return false to ""
    }

    private fun ensureChannel() {
        if (Build.VERSION.SDK_INT >= 26) {
            val ch = NotificationChannel(CH_ID, "JARVIS Aegis Alerts", NotificationManager.IMPORTANCE_HIGH)
            getSystemService(NotificationManager::class.java).createNotificationChannel(ch)
        }
    }

    private fun postAlertNotification(msg: String) {
        ensureChannel()
        val pi = PendingIntent.getActivity(this, 9, Intent(this, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE)
        val notif = NotificationCompat.Builder(this, CH_ID)
            .setSmallIcon(android.R.drawable.stat_sys_warning)
            .setContentTitle("JARVIS Aegis Alert")
            .setContentText(msg)
            .setStyle(NotificationCompat.BigTextStyle().bigText(msg))
            .setPriority(NotificationCompat.PRIORITY_HIGH)
            .setContentIntent(pi)
            .setAutoCancel(true)
            .build()
        try { getSystemService(NotificationManager::class.java).notify(NOTIF_ID, notif) } catch (_: Exception) {}
    }
}
