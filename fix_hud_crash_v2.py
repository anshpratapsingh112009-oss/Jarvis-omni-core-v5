import os

# 1. Create OverlayLifecycleHost.kt
host_code = r'''package com.smilespreader05.jarvis

import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleOwner
import androidx.lifecycle.LifecycleRegistry
import androidx.lifecycle.ViewModelStore
import androidx.lifecycle.ViewModelStoreOwner
import androidx.savedstate.SavedStateRegistry
import androidx.savedstate.SavedStateRegistryController
import androidx.savedstate.SavedStateRegistryOwner

class OverlayLifecycleHost : LifecycleOwner, ViewModelStoreOwner, SavedStateRegistryOwner {
    private val lifecycleRegistry = LifecycleRegistry(this)
    private val store = ViewModelStore()
    private val controller = SavedStateRegistryController.create(this)

    init {
        controller.performAttach()
        controller.performRestore(null)
        lifecycleRegistry.currentState = Lifecycle.State.RESUMED
    }

    override val lifecycle: Lifecycle get() = lifecycleRegistry
    override val viewModelStore: ViewModelStore get() = store
    override val savedStateRegistry: SavedStateRegistry get() = controller.savedStateRegistry

    fun destroy() {
        lifecycleRegistry.currentState = Lifecycle.State.DESTROYED
        store.clear()
    }
}
'''
open("app/src/main/java/com/smilespreader05/jarvis/OverlayLifecycleHost.kt", "w", encoding="utf-8").write(host_code)
print("wrote OverlayLifecycleHost.kt")

# 2. Patch JarvisHudService.kt to use OverlayLifecycleHost properly
hud_path = "app/src/main/java/com/smilespreader05/jarvis/JarvisHudService.kt"
s = open(hud_path, encoding="utf-8").read()

# Replace old HudLifecycleOwner with new OverlayLifecycleHost usage
# First, remove the old HudLifecycleOwner inner class
import re
s = re.sub(r'private class HudLifecycleOwner : LifecycleOwner.*?\n    \}\n', '', s, flags=re.DOTALL)

# Replace hudOwner declaration
s = s.replace("private val hudOwner = HudLifecycleOwner()", "private val hudOwner = OverlayLifecycleHost()")

# In attachOverlay(), ensure ComposeView is wrapped and owners are set correctly
old_attach = """val cv = ComposeView(this).apply {
            visibility = View.GONE
            setViewTreeLifecycleOwner(hudOwner)
            setViewTreeSavedStateRegistryOwner(hudOwner)
            setViewTreeViewModelStoreOwner(hudOwner)
        }"""

new_attach = """val cv = ComposeView(this).apply {
            visibility = View.GONE
            setViewTreeLifecycleOwner(hudOwner)
            setViewTreeSavedStateRegistryOwner(hudOwner)
            setViewTreeViewModelStoreOwner(hudOwner)
            // Important: dispose composition when detached
            setViewCompositionStrategy(androidx.compose.ui.platform.ViewCompositionStrategy.DisposeOnDetachedFromWindow)
        }"""

if old_attach in s:
    s = s.replace(old_attach, new_attach)
    print("patched ComposeView lifecycle owners")

# Ensure token is null for TYPE_APPLICATION_OVERLAY
old_params = """WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or
                    WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS,
            PixelFormat.TRANSLUCENT
        ).apply {
            gravity = Gravity.TOP or Gravity.START
            x = (16 * density).toInt()
            y = (160 * density).toInt()
        }"""

new_params = """WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or
                    WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS,
            PixelFormat.TRANSLUCENT
        ).apply {
            gravity = Gravity.TOP or Gravity.START
            x = (16 * density).toInt()
            y = (160 * density).toInt()
            token = null // Required for overlay windows
        }"""

if old_params in s:
    s = s.replace(old_params, new_params)
    print("set token = null in LayoutParams")

# In onDestroy, call hudOwner.destroy() already exists, but ensure it's called
if "hudOwner.destroy()" not in s:
    s = s.replace("scope.cancel()", "hudOwner.destroy()\n        scope.cancel()")
    print("ensured hudOwner.destroy() in onDestroy")

# Add logging for addView failure
old_add = """try {
            wm.addView(container, wlp)
        } catch (e: Exception) {
            android.util.Log.e("JarvisHud", "addView failed: ${e.message}")
            stopSelf()
        }"""

if old_add not in s:
    s = s.replace("try { wm.addView(container, wlp) } catch (_: Exception) {}",
                  """try {
            wm.addView(container, wlp)
        } catch (e: Exception) {
            android.util.Log.e("JarvisHud", "addView failed: ${e.message}")
            stopSelf()
        }""")

open(hud_path, "w", encoding="utf-8").write(s)
print("patched JarvisHudService.kt")

# 3. Patch MainActivity to delay HUD start slightly after permission grant
ma_path = "app/src/main/java/com/smilespreader05/jarvis/MainActivity.kt"
m = open(ma_path, encoding="utf-8").read()

old_launcher = """val overlayLauncher = rememberLauncherForActivityResult(ActivityResultContracts.StartActivityForResult()) {
        hasOverlay = Settings.canDrawOverlays(context)
        if (hasOverlay) {
            try {
                ContextCompat.startForegroundService(context, Intent(context, JarvisHudService::class.java))
            } catch (e: Exception) {
                JarvisVoiceService.logState.value += "\\nHUD start failed: ${e.message}"
            }
        }
    }"""

new_launcher = """val overlayLauncher = rememberLauncherForActivityResult(ActivityResultContracts.StartActivityForResult()) {
        hasOverlay = Settings.canDrawOverlays(context)
        if (hasOverlay) {
            // Small delay to let system settle permission
            android.os.Handler(android.os.Looper.getMainLooper()).postDelayed({
                try {
                    ContextCompat.startForegroundService(context, Intent(context, JarvisHudService::class.java))
                    JarvisVoiceService.logState.value += "\\nHUD Starting..."
                } catch (e: Exception) {
                    JarvisVoiceService.logState.value += "\\nHUD start failed: ${e.message}"
                }
            }, 300)
        }
    }"""

if old_launcher in m:
    m = m.replace(old_launcher, new_launcher)
    print("added delayed HUD start after permission")
else:
    print("WARN: overlayLauncher pattern not found")

open(ma_path, "w", encoding="utf-8").write(m)
print("patched MainActivity.kt")
print("done")
