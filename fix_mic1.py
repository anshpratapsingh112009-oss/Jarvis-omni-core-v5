content = r'''package com.smilespreader05.jarvis

import android.content.Context
import android.content.Intent
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.speech.RecognitionListener
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer

class VoiceRecognizer(private val context: Context) {
    enum class Mode { IDLE, MANUAL, LIVE, WAKE }

    var mode: Mode = Mode.IDLE
        private set

    private var sr: SpeechRecognizer? = null
    private val main = Handler(Looper.getMainLooper())
    @Volatile private var paused = false
    private var onFinal: ((String) -> Unit)? = null
    private var onPartial: ((String) -> Unit)? = null
    private var onErrorCb: ((Int) -> Unit)? = null
    private var langTag = "en-IN"

    fun isAvailable(): Boolean = SpeechRecognizer.isRecognitionAvailable(context)

    fun startManual(onFinal: (String) -> Unit, onPartial: ((String) -> Unit)? = null, onError: ((Int) -> Unit)? = null) {
        stopInternal()
        mode = Mode.MANUAL
        paused = false
        this.onFinal = onFinal; this.onPartial = onPartial; this.onErrorCb = onError
        createAndListen()
    }

    fun startLive(onFinal: (String) -> Unit) {
        stopInternal()
        mode = Mode.LIVE
        paused = false
        this.onFinal = onFinal; this.onPartial = null; this.onErrorCb = null
        createAndListen()
    }

    fun startWake(onWake: (String) -> Unit) {
        stopInternal()
        mode = Mode.WAKE
        paused = false
        this.onFinal = onWake; this.onPartial = null; this.onErrorCb = null
        createAndListen()
    }

    fun pause() {
        paused = true
        main.post { try { sr?.cancel() } catch (_: Exception) {} }
    }

    fun resume() {
        if (mode == Mode.IDLE) return
        paused = false
        createAndListen()
    }

    fun stop() {
        mode = Mode.IDLE
        paused = false
        stopInternal()
    }

    private fun stopInternal() {
        main.post {
            try { sr?.cancel(); sr?.destroy() } catch (_: Exception) {}
            sr = null
        }
    }

    private fun createAndListen() {
        main.post {
            if (paused || mode == Mode.IDLE) return@post
            try { sr?.cancel(); sr?.destroy() } catch (_: Exception) {}
            sr = SpeechRecognizer.createSpeechRecognizer(context)
            sr?.setRecognitionListener(object : RecognitionListener {
                override fun onReadyForSpeech(params: Bundle?) {}
                override fun onBeginningOfSpeech() {}
                override fun onRmsChanged(rmsdB: Float) {}
                override fun onBufferReceived(buffer: ByteArray?) {}
                override fun onEndOfSpeech() {}

                override fun onError(error: Int) {
                    val isSilence = error == SpeechRecognizer.ERROR_NO_MATCH ||
                            error == SpeechRecognizer.ERROR_SPEECH_TIMEOUT

                    // Manual mode: do NOT loop infinitely
                    if (mode == Mode.MANUAL) {
                        mode = Mode.IDLE
                        paused = false
                        if (isSilence) onErrorCb?.invoke(-1) else onErrorCb?.invoke(error)
                        return
                    }

                    // Live / Wake: silence is normal, don't spam UI logs
                    if (!isSilence) onErrorCb?.invoke(error)
                    if (paused || mode == Mode.IDLE) return

                    val delayMs = when {
                        error == SpeechRecognizer.ERROR_RECOGNIZER_BUSY -> 1500L
                        isSilence -> 900L
                        else -> 1200L
                    }
                    main.postDelayed({
                        if (!paused && mode != Mode.IDLE) createAndListen()
                    }, delayMs)
                }

                override fun onResults(results: Bundle?) {
                    val txt = results?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)
                        ?.firstOrNull().orEmpty()
                    when (mode) {
                        Mode.WAKE -> {
                            if (txt.lowercase().contains("jarvis")) {
                                mode = Mode.IDLE
                                paused = false
                                onFinal?.invoke(txt)
                            } else if (!paused) {
                                main.postDelayed({
                                    if (!paused && mode == Mode.WAKE) createAndListen()
                                }, 200L)
                            }
                        }
                        Mode.LIVE -> {
                            if (txt.isNotBlank()) onFinal?.invoke(txt)
                            if (!paused && mode == Mode.LIVE) {
                                main.postDelayed({
                                    if (!paused && mode == Mode.LIVE) createAndListen()
                                }, 150L)
                            }
                        }
                        Mode.MANUAL -> {
                            if (txt.isNotBlank()) onFinal?.invoke(txt)
                            mode = Mode.IDLE
                        }
                        Mode.IDLE -> {}
                    }
                }

                override fun onPartialResults(partialResults: Bundle?) {
                    val t = partialResults?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)
                        ?.firstOrNull().orEmpty()
                    if (t.isNotBlank()) onPartial?.invoke(t)
                }

                override fun onEvent(eventType: Int, params: Bundle?) {}
            })

            val intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
                putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                putExtra(RecognizerIntent.EXTRA_LANGUAGE, langTag)
                putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, mode == Mode.MANUAL)
                putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 1)
            }
            try { sr?.startListening(intent) } catch (_: Exception) {}
        }
    }
}
'''
open("app/src/main/java/com/smilespreader05/jarvis/VoiceRecognizer.kt", "w", encoding="utf-8").write(content)
print("wrote clean VoiceRecognizer.kt")
