package com.smilespreader05.jarvis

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
        JarvisVoiceService.logState.value += "\n♿ Ghost Automation ON"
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

    private fun findNodeByText(root: AccessibilityNodeInfo?, query: String): AccessibilityNodeInfo? {
        if (root == null) return null
        val q = query.trim().lowercase()
        val text = root.text?.toString()?.lowercase().orEmpty()
        val desc = root.contentDescription?.toString()?.lowercase().orEmpty()
        if (text.contains(q) || desc.contains(q)) return root

        for (i in 0 until root.childCount) {
            val child = root.getChild(i) ?: continue
            val found = findNodeByText(child, query)
            if (found != null) return found
        }
        return null
    }

    private fun clickNodeOrParent(node: AccessibilityNodeInfo?): Boolean {
        var cur = node ?: return false
        var depth = 0
        while (depth < 6) {
            if (cur.isClickable && cur.performAction(AccessibilityNodeInfo.ACTION_CLICK)) return true
            val parent = cur.parent ?: break
            cur = parent
            depth++
        }
        if (cur.performAction(AccessibilityNodeInfo.ACTION_CLICK)) return true
        // Fallback: gesture tap at bounds center
        val bounds = android.graphics.Rect()
        node.getBoundsInScreen(bounds)
        if (bounds.width() > 0 && bounds.height() > 0) {
            val path = Path().apply { moveTo(bounds.exactCenterX(), bounds.exactCenterY()) }
            val g = GestureDescription.Builder()
                .addStroke(GestureDescription.StrokeDescription(path, 0, 80))
                .build()
            return dispatchGesture(g, null, null)
        }
        return false
    }

    fun clickByText(text: String): String {
        val root = rootInActiveWindow ?: return "Active window unavailable"
        val node = findNodeByText(root, text)
            ?: return "Text '$text' not found on screen"
        return if (clickNodeOrParent(node)) "Clicked '$text'" else "Found '$text' but click failed"
    }

    fun typeIntoFocused(text: String): String {
        val root = rootInActiveWindow ?: return "Active window unavailable"
        val target = findEditableNode(root) ?: return "No editable input box found"
        val args = Bundle().apply {
            putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE, text)
        }
        return if (target.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT, args)) {
            "Typed: $text"
        } else {
            "Typing failed"
        }
    }

    private fun findEditableNode(root: AccessibilityNodeInfo?): AccessibilityNodeInfo? {
        if (root == null) return null
        if (root.isEditable || (root.className?.toString()?.contains("EditText") == true)) return root
        if (root.isFocused && root.isEditable) return root
        for (i in 0 until root.childCount) {
            val res = findEditableNode(root.getChild(i))
            if (res != null) return res
        }
        return null
    }

    private fun sleep(ms: Long) { try { Thread.sleep(ms) } catch (_: InterruptedException) {} }

    private fun launchPkg(pkg: String): Boolean {
        val i = packageManager.getLaunchIntentForPackage(pkg) ?: return false
        i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        return try { startActivity(i); true } catch (_: Exception) { false }
    }

    fun whatsAppAutoSend(contact: String, message: String): String {
        val pkg = when {
            launchPkg("com.whatsapp") -> "com.whatsapp"
            launchPkg("com.whatsapp.w4b") -> "com.whatsapp.w4b"
            else -> return "WhatsApp not installed"
        }
        sleep(1800)
        val root1 = rootInActiveWindow
        val searchNode = root1?.findAccessibilityNodeInfosByViewId("$pkg:id/menuitem_search")?.firstOrNull()
            ?: findNodeByText(root1, "search")
            ?: findNodeByText(root1, "chats")
        clickNodeOrParent(searchNode)
        sleep(700)
        val root2 = rootInActiveWindow
        val edit = findEditableNode(root2)
        if (edit != null) {
            val args = Bundle().apply {
                putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE, contact)
            }
            edit.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT, args)
        }
        sleep(1000)
        val root3 = rootInActiveWindow
        val contactNode = findNodeByText(root3, contact)
        if (contactNode == null || !clickNodeOrParent(contactNode)) {
            return "Contact '$contact' not found"
        }
        sleep(1000)
        val root4 = rootInActiveWindow
        val msgBox = root4?.findAccessibilityNodeInfosByViewId("$pkg:id/entry")?.firstOrNull()
            ?: findEditableNode(root4)
            ?: return "Message box not found"
        val args = Bundle().apply {
            putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE, message)
        }
        msgBox.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT, args)
        sleep(500)
        val root5 = rootInActiveWindow
        val sendBtn = root5?.findAccessibilityNodeInfosByViewId("$pkg:id/send")?.firstOrNull()
            ?: findNodeByText(root5, "Send")
        if (sendBtn == null || !clickNodeOrParent(sendBtn)) {
            return "Send button not found"
        }
        return "WhatsApp sent to $contact"
    }
}
