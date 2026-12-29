package com.smilespreader05.jarvis

import android.content.Context
import android.hardware.Sensor
import android.hardware.SensorEvent
import android.hardware.SensorEventListener
import android.hardware.SensorManager

class ProximityWaveDetector(
    context: Context,
    private val onDoubleWave: () -> Unit
) : SensorEventListener {

    private val sm = context.getSystemService(Context.SENSOR_SERVICE) as SensorManager
    private val sensor: Sensor? = sm.getDefaultSensor(Sensor.TYPE_PROXIMITY)
    private var maxRange: Float = 5f
    private var isNear = false
    private var waveCount = 0
    private var lastWaveTime = 0L
    private var active = false

    fun start(): Boolean {
        val s = sensor ?: return false
        maxRange = if (s.maximumRange > 0f) s.maximumRange else 5f
        active = true
        waveCount = 0
        isNear = false
        sm.registerListener(this, s, SensorManager.SENSOR_DELAY_NORMAL)
        return true
    }

    fun stop() {
        if (!active) return
        active = false
        sm.unregisterListener(this)
    }

    override fun onSensorChanged(event: SensorEvent) {
        if (!active) return
        val value = event.values[0]
        val nearNow = value < maxRange
        if (nearNow && !isNear) {
            val now = System.currentTimeMillis()
            if (now - lastWaveTime > 1800L) waveCount = 0
            waveCount++
            lastWaveTime = now
            if (waveCount >= 2) {
                waveCount = 0
                onDoubleWave()
            }
        }
        isNear = nearNow
    }

    override fun onAccuracyChanged(sensor: Sensor?, accuracy: Int) {}
}
