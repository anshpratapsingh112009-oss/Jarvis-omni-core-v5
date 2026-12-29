files = {}

files["app/src/main/java/com/smilespreader05/jarvis/TtsEngine.kt"] = '''package com.smilespreader05.jarvis

import android.content.Context
import android.os.Handler
import android.os.Looper
import android.speech.tts.TextToSpeech
import android.speech.tts.UtteranceProgressListener
import java.util.Collections
import java.util.Locale

class TtsEngine(private val context: Context) {
    private val main = Handler(Looper.getMainLooper())
    private var tts: TextToSpeech? = null
    private var ready = false
    private val finished: MutableSet<String> = Collections.synchronizedSet(mutableSetOf())
    var onDone: (() -> Unit)? = null
    var muted: Boolean = false

    fun init(onReady: () -> Unit = {}) {
        main.post {
            tts = TextToSpeech(context) { status ->
                ready = status == TextToSpeech.SUCCESS
                if (ready) {
                    try {
                        tts?.language = Locale.Builder().setLanguage("en").setRegion("IN").build()
                    } catch (_: Exception) {}
                    tts?.setOnUtteranceProgressListener(object : UtteranceProgressListener() {
                        override fun onStart(utteranceId: String?) {}
                        override fun onDone(utteranceId: String?) { finish(utteranceId) }
                        @Deprecated("Deprecated")
                        override fun onError(utteranceId: String?) { finish(utteranceId) }
                        override fun onError(utteranceId: String?, errorCode: Int) { finish(utteranceId) }
                        override fun onStop(utteranceId: String?, interrupted: Boolean) { finish(utteranceId) }
                    })
                    onReady()
                }
            }
        }
    }

    private fun finish(id: String?) {
        val key = id ?: return
        if (!finished.add(key)) return
        main.post { onDone?.invoke() }
    }

    fun speak(text: String, flush: Boolean = true) {
        main.post {
            if (muted || !ready || tts == null) { onDone?.invoke(); return@post }
            val clean = text.replace(Regex("[*_`#]"), " ").trim()
            if (clean.isBlank()) { onDone?.invoke(); return@post }
            val mode = if (flush) TextToSpeech.QUEUE_FLUSH else TextToSpeech.QUEUE_ADD
            val id = "j_" + System.nanoTime()
            val rc = tts?.speak(clean, mode, null, id)
            if (rc != TextToSpeech.SUCCESS) { onDone?.invoke() }
        }
    }

    fun stop() { main.post { tts?.stop() } }

    fun shutdown() {
        main.post {
            try { tts?.stop(); tts?.shutdown() } catch (_: Exception) {}
            tts = null; ready = false
        }
    }
}
'''

for name, content in files.items():
    with open(name, "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", name)
