cam = r'''package com.smilespreader05.jarvis

import android.content.Context
import androidx.camera.core.CameraSelector
import androidx.camera.core.ImageAnalysis
import androidx.camera.lifecycle.ProcessCameraProvider
import androidx.lifecycle.LifecycleOwner
import androidx.core.content.ContextCompat
import java.util.concurrent.Executors

class CameraHandWaveTrigger(
    private val context: Context,
    private val onWave: () -> Unit
) {
    private val executor = Executors.newSingleThreadExecutor()
    @Volatile private var lastLum = -1.0
    @Volatile private var lastTrigger = 0L
    @Volatile private var enabled = false
    private var provider: ProcessCameraProvider? = null

    @androidx.camera.core.ExperimentalGetImage
    fun start(owner: LifecycleOwner): Boolean {
        if (enabled) return true
        return try {
            val future = ProcessCameraProvider.getInstance(context)
            future.addListener({
                try {
                    val p = future.get()
                    provider = p
                    val analysis = ImageAnalysis.Builder()
                        .setBackpressureStrategy(ImageAnalysis.STRATEGY_KEEP_ONLY_LATEST)
                        .build()
                    analysis.setAnalyzer(executor) { proxy ->
                        val buf = proxy.planes.firstOrNull()?.buffer
                        if (buf != null && buf.remaining() > 64) {
                            val step = (buf.remaining() / 32).coerceAtLeast(1)
                            var sum = 0L
                            var cnt = 0
                            var idx = buf.position()
                            val limit = buf.limit()
                            while (idx < limit && cnt < 32) {
                                sum += (buf.get(idx).toInt() and 0xFF)
                                idx += step
                                cnt++
                            }
                            val avg = if (cnt > 0) sum.toDouble() / cnt else 0.0
                            if (lastLum >= 0 && kotlin.math.abs(avg - lastLum) > 18.0) {
                                val now = System.currentTimeMillis()
                                if (now - lastTrigger > 1800L) {
                                    lastTrigger = now
                                    onWave()
                                }
                            }
                            lastLum = avg
                        }
                        proxy.close()
                    }
                    p.unbindAll()
                    p.bindToLifecycle(owner, CameraSelector.DEFAULT_FRONT_CAMERA, analysis)
                    enabled = true
                } catch (_: Exception) {}
            }, ContextCompat.getMainExecutor(context))
            true
        } catch (_: Exception) { false }
    }

    fun stop() {
        enabled = false
        try { provider?.unbindAll() } catch (_: Exception) {}
        try { executor.shutdown() } catch (_: Exception) {}
    }

    fun isEnabled(): Boolean = enabled
}
'''
open("app/src/main/java/com/smilespreader05/jarvis/CameraHandWaveTrigger.kt", "w", encoding="utf-8").write(cam)

vlock = r'''package com.smilespreader05.jarvis

import android.content.Context

class VoiceLockManager(context: Context) {
    private val prefs = context.applicationContext
        .getSharedPreferences("jarvis_voice_lock", Context.MODE_PRIVATE)

    fun enableWithPassphrase(passphrase: String): String {
        val p = passphrase.trim().lowercase()
        if (p.length < 3) return "Passphrase too short"
        prefs.edit().putBoolean("enabled", true).putString("phrase", p).apply()
        return "Voice Lock enabled with passphrase '$p'"
    }

    fun disable(): String {
        prefs.edit().putBoolean("enabled", false).apply()
        return "Voice Lock disabled"
    }

    fun isEnabled(): Boolean = prefs.getBoolean("enabled", false)

    fun verify(text: String): Boolean {
        if (!isEnabled()) return true
        val phrase = prefs.getString("phrase", "") ?: ""
        if (phrase.isBlank()) return true
        return text.lowercase().contains(phrase)
    }

    fun stripPassphrase(text: String): String {
        if (!isEnabled()) return text
        val phrase = prefs.getString("phrase", "") ?: return text
        return text.replace(phrase, "", ignoreCase = true).trim()
    }
}
'''
open("app/src/main/java/com/smilespreader05/jarvis/VoiceLockManager.kt", "w", encoding="utf-8").write(vlock)
print("wrote CameraHandWaveTrigger + VoiceLockManager")
