package com.smilespreader05.jarvis

import android.animation.ValueAnimator
import android.content.Context
import android.graphics.*
import android.view.View
import android.view.animation.LinearInterpolator

class ArcReactorView(context: Context) : View(context) {

    companion object {
        const val STATE_IDLE = "IDLE"
        const val STATE_ACTIVE = "ACTIVE"
        const val STATE_ALERT = "ALERT"
    }

    private var state = STATE_IDLE
    private var angle = 0f

    private val bgPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.parseColor("#CC0A0E27")
        style = Paint.Style.FILL
    }
    private val ringPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeWidth = 5f
    }
    private val corePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.FILL
    }

    private val animator = ValueAnimator.ofFloat(0f, 360f).apply {
        duration = 3200
        repeatCount = ValueAnimator.INFINITE
        interpolator = LinearInterpolator()
        addUpdateListener {
            angle = it.animatedValue as Float
            invalidate()
        }
    }

    init {
        setLayerType(LAYER_TYPE_HARDWARE, null)
    }

    fun setReactorState(newState: String) {
        if (state != newState) {
            state = newState
            invalidate()
        }
    }

    private fun stateColor(): Int = when (state) {
        STATE_ALERT -> Color.parseColor("#FF1744")
        STATE_ACTIVE -> Color.parseColor("#FFD600")
        else -> Color.parseColor("#00E5FF")
    }

    override fun onAttachedToWindow() {
        super.onAttachedToWindow()
        if (!animator.isStarted) animator.start()
    }

    override fun onDetachedFromWindow() {
        animator.cancel()
        super.onDetachedFromWindow()
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val cx = width / 2f
        val cy = height / 2f
        val r = minOf(cx, cy) - 6f
        val col = stateColor()

        canvas.drawCircle(cx, cy, r, bgPaint)

        ringPaint.color = col
        ringPaint.alpha = 90
        ringPaint.strokeWidth = 4f
        canvas.drawCircle(cx, cy, r * 0.86f, ringPaint)

        ringPaint.alpha = 220
        ringPaint.strokeWidth = 5f
        val rect1 = RectF(cx - r * 0.68f, cy - r * 0.68f, cx + r * 0.68f, cy + r * 0.68f)
        canvas.drawArc(rect1, angle, 110f, false, ringPaint)
        canvas.drawArc(rect1, angle + 180f, 110f, false, ringPaint)

        ringPaint.strokeWidth = 3f
        ringPaint.alpha = 170
        val rect2 = RectF(cx - r * 0.46f, cy - r * 0.46f, cx + r * 0.46f, cy + r * 0.46f)
        canvas.drawArc(rect2, -angle * 1.4f, 140f, false, ringPaint)

        corePaint.color = col
        corePaint.alpha = 90
        canvas.drawCircle(cx, cy, r * 0.34f, corePaint)
        corePaint.alpha = 255
        canvas.drawCircle(cx, cy, r * 0.18f, corePaint)
    }
}
