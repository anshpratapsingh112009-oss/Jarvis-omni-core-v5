package com.smilespreader05.jarvis

import android.content.Context
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import java.util.concurrent.atomic.AtomicInteger

class VoiceOrchestrator(
    context: Context,
    private val reflex: ReflexBrain,
    private val neural: NeuralBrain,
    private val streamer: NeuralStreamer,
    private val onLog: (String) -> Unit
) {
    private val tts = TtsEngine(context.applicationContext)
    private val recog = VoiceRecognizer(context.applicationContext)
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main)
    private val pendingTts = AtomicInteger(0)
    private val history = mutableListOf<Pair<String, String>>()
    private val voiceLock = VoiceLockManager(context.applicationContext)
    private val batteryAware = BatteryAwareManager(context.applicationContext)
    @Volatile private var liveEnabled = false
    @Volatile private var wakeEnabled = false
    @Volatile private var streamingActive = false
    var muted: Boolean = false
        private set

    init {
        tts.init { onLog("TTS ready") }
        tts.onDone = {
            val left = pendingTts.decrementAndGet()
            if (left <= 0) {
                pendingTts.set(0)
                if (!streamingActive) onSpeechFullyDone()
            }
        }
    }

    fun modeLabel(): String = when {
        liveEnabled -> "LIVE"
        wakeEnabled -> "WAKE"
        recog.mode == VoiceRecognizer.Mode.MANUAL -> "MANUAL"
        else -> "IDLE"
    }

    fun startLive() {
        wakeEnabled = false
        liveEnabled = true
        recog.stop()
        recog.startLive { text ->
            recog.pause()
            handleCommand(text)
        }
        onLog("🔵 Live mode ON — speak freely")
    }

    fun startWake() {
        liveEnabled = false
        wakeEnabled = true
        recog.stop()
        listenWake()
        onLog("🟡 Wake-word ON — say JARVIS")
    }

    private fun listenWake() {
        recog.startWake { heard ->
            val cmd = heard.replace(Regex("(?i)\\bjarvis\\b"), "").trim()
            if (cmd.isEmpty()) {
                onLog("🔔 Wake detected — speak command")
                recog.startManual({ t -> if (t.isNotBlank()) handleCommand(t) },
                    onError = { err ->
                        if (err != 6 && err != 7 && err != -1) onLog("Mic error: $err")
                        if (wakeEnabled) scope.launch {
                            delay(400)
                            if (wakeEnabled && recog.mode != VoiceRecognizer.Mode.WAKE) listenWake()
                        }
                    })
            } else {
                onLog("🔔 Wake: $cmd")
                handleCommand(cmd)
            }
        }
    }

    fun startManualMic() {
        if (!recog.isAvailable()) { onLog("SpeechRecognizer unavailable"); return }
        liveEnabled = false
        wakeEnabled = false
        recog.stop()
        recog.startManual(
            onFinal = { t -> if (t.isNotBlank()) handleCommand(t) },
            onError = { e ->
                if (e == -1 || e == 7 || e == 6) {
                    onLog("🎤 Kuch sunai nahi diya — dobara MIC dabayein")
                } else {
                    onLog("Mic error: $e")
                }
            }
        )
        onLog("🎤 Listening (manual)...")
    }

    fun processExternalText(text: String) {
        if (text.isBlank()) return
        liveEnabled = false
        wakeEnabled = false
        handleCommand(text)
    }

    fun stopAll() {
        liveEnabled = false
        wakeEnabled = false
        recog.stop()
        tts.stop()
        pendingTts.set(0)
        onLog("⏹ Stopped")
    }

    fun toggleMute(): Boolean {
        muted = !muted
        tts.muted = muted
        onLog(if (muted) "🔇 Muted" else "🔊 Unmuted")
        return muted
    }

    fun speakAlert(message: String) {
        onLog("🚨 $message")
        pendingTts.incrementAndGet()
        tts.speak(message, flush = true)
    }

    fun shutdownAll() {
        try { recog.stop(); tts.shutdown() } catch (_: Exception) {}
        scope.cancel()
    }

    private fun handleCommand(raw: String) {
        val original = raw.trim()
        if (original.isEmpty()) return
        if (voiceLock.isEnabled() && !voiceLock.verify(original)) {
            onLog("🔒 Voice Lock: passphrase required")
            onLog("🔒 Voice Lock: '${original.take(40)}' ignored")
            onSpeechFullyDone()
            return
        }
        val text = voiceLock.stripPassphrase(original).ifBlank { original }
        if (text.isEmpty()) return
        onLog("🎤 $text")
        if (batteryAware.isLowPowerMode()) {
            onLog("🔋 Low battery (${batteryAware.currentBatteryPct()}%) — text/reflex mode advised")
        }
        val r = reflex.process(text)
        if (r.handled) {
            onLog("⚡ ${r.reply}")
            speakReply(text, r.reply)
            return
        }
        scope.launch {
            onLog("🧠 Thinking...")
            streamingActive = true
            var firstChunk = true
            var anySentence = false
            val res = streamer.askStream(text, history) { sentence ->
                anySentence = true
                val flush = firstChunk
                firstChunk = false
                scope.launch(Dispatchers.Main) {
                    pendingTts.incrementAndGet()
                    tts.speak(sentence, flush)
                }
                onLog("🤖 $sentence")
            }
            streamingActive = false
            when (res) {
                is NeuralBrain.AiResult.Success -> {
                    if (!anySentence) {
                        speakReply(text, res.text)
                    } else {
                        addHistory(text, res.text)
                        if (pendingTts.get() <= 0) onSpeechFullyDone()
                    }
                }
                is NeuralBrain.AiResult.Error -> {
                    onLog("⚠ ${res.message} — fallback")
                    when (val fb = neural.ask(text, history)) {
                        is NeuralBrain.AiResult.Success -> speakReply(text, fb.text)
                        is NeuralBrain.AiResult.Error -> {
                            onLog("❌ ${fb.message}")
                            if (pendingTts.get() <= 0) onSpeechFullyDone()
                        }
                    }
                }
            }
        }
    }

    private fun speakReply(user: String, reply: String) {
        addHistory(user, reply)
        pendingTts.incrementAndGet()
        tts.speak(reply, flush = true)
    }

    private fun addHistory(user: String, reply: String) {
        history.add(user to reply)
        while (history.size > 8) history.removeAt(0)
    }

    private fun onSpeechFullyDone() {
        if (liveEnabled) {
            scope.launch {
                delay(200)
                if (liveEnabled) recog.resume()
            }
        } else if (wakeEnabled) {
            scope.launch {
                delay(250)
                if (wakeEnabled && recog.mode == VoiceRecognizer.Mode.IDLE) listenWake()
            }
        }
    }
}
