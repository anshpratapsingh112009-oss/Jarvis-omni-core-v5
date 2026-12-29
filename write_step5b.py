content = '''package com.smilespreader05.jarvis

import android.accessibilityservice.AccessibilityService
import android.accessibilityservice.GestureDescription
import android.content.Intent
import android.graphics.Path
import android.os.Build
import android.os.Bundle
import android.view.accessibility.AccessibilityEvent
import android.view.accessibility.AccessibilityNodeInfo

class JarvisAccessibilityService : AccessibilityService() {

    companion object {
        @Volatile
        var instance: JarvisAccessibilityService? = null
            private set

        fun isRunning(): Boolean = instance != null
    }

    override fun onServiceConnected() {
        super.onServiceConnected()
        instance = this
        JarvisVoiceService.logState.value += "\\n♿ Ghost Automation ON"
    }

    override fun onAccessibilityEvent(event: AccessibilityEvent?) {}
    override fun onInterrupt() {}

    override fun onDestroy() {
        instance = null
        super.onDestroy()
    }

    override fun onUnbind(intent: Intent?): Boolean {
        instance = null
        return super.onUnbind(intent)
    }

    fun performScroll(direction: String): String {
        val d = direction.lowercase().trim()
        val w = resources.displayMetrics.widthPixels.toFloat()
        val h = resources.displayMetrics.heightPixels.toFloat()
        val cx = w / 2f
        val startY: Float
        val endY: Float
        when {
            d.contains("down") || d.contains("neeche") -> {
                startY = h * 0.75f
                endY = h * 0.25f
            }
            d.contains("up") || d.contains("upar") -> {
                startY = h * 0.25f
                endY = h * 0.75f
            }
            else -> return "Unknown scroll direction: $direction"
        }
        val path = Path().apply {
            moveTo(cx, startY)
            lineTo(cx, endY)
        }
        val gesture = GestureDescription.Builder()
            .addStroke(GestureDescription.StrokeDescription(path, 0, 280))
            .build()
        val ok = dispatchGesture(gesture, null, null)
        return if (ok) "Scrolled $d" else "Scroll gesture failed"
    }

    fun performGlobal(action: String): String {
        val act = when (action.lowercase().trim()) {
            "home" -> GLOBAL_ACTION_HOME
            "back" -> GLOBAL_ACTION_BACK
            "recents", "recent", "overview" -> GLOBAL_ACTION_RECENTS
            "notifications", "shade" -> GLOBAL_ACTION_NOTIFICATIONS
            else -> return "Unknown global action: $action"
        }
        val ok = performGlobalAction(act)
        return if (ok) "Action $action done" else "Global action failed"
    }
'''
with open("app/src/main/java/com/smilespreader05/jarvis/JarvisAccessibilityService.kt", "w", encoding="utf-8") as f:
    f.write(content)
print("wrote JarvisAccessibilityService.kt part 1")
