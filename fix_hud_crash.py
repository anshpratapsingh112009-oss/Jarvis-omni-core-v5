# 1. Patch JarvisHudService.kt
hud_path = "app/src/main/java/com/smilespreader05/jarvis/JarvisHudService.kt"
s = open(hud_path, encoding="utf-8").read()

# 1a. Add overlay permission check in onCreate
old_oncreate = """override fun onCreate() {
        super.onCreate()
        wm = getSystemService(Context.WINDOW_SERVICE) as WindowManager
        createChannel()
        ensureForeground()
        attachOverlay()
        setupProximity()
        observeVoiceState()
    }"""

new_oncreate = """override fun onCreate() {
        super.onCreate()
        if (!android.provider.Settings.canDrawOverlays(this)) {
            android.util.Log.e("JarvisHud", "Overlay permission missing, stopping service")
            stopSelf()
            return
        }
        wm = getSystemService(Context.WINDOW_SERVICE) as WindowManager
        createChannel()
        ensureForeground()
        attachOverlay()
        setupProximity()
        observeVoiceState()
    }"""

if old_oncreate in s:
    s = s.replace(old_oncreate, new_oncreate)
    print("patched onCreate permission check")
else:
    print("WARN: onCreate pattern not found")

# 1b. Change START_STICKY to START_NOT_STICKY
if "return START_STICKY" in s:
    s = s.replace("return START_STICKY", "return START_NOT_STICKY")
    print("changed to START_NOT_STICKY")

# 1c. Wrap addView already has try-catch, ensure it stops service on failure
old_add = """try { wm.addView(container, wlp) } catch (_: Exception) {}"""
new_add = """try {
            wm.addView(container, wlp)
        } catch (e: Exception) {
            android.util.Log.e("JarvisHud", "addView failed: ${e.message}")
            stopSelf()
        }"""
if old_add in s:
    s = s.replace(old_add, new_add)
    print("patched addView failure handling")

open(hud_path, "w", encoding="utf-8").write(s)

# 2. Patch MainActivity.kt
ma_path = "app/src/main/java/com/smilespreader05/jarvis/MainActivity.kt"
m = open(ma_path, encoding="utf-8").read()

# 2a. Wrap startForegroundService in try-catch in overlayLauncher
old_launcher = """val overlayLauncher = rememberLauncherForActivityResult(ActivityResultContracts.StartActivityForResult()) {
        hasOverlay = Settings.canDrawOverlays(context)
        if (hasOverlay) {
            ContextCompat.startForegroundService(context, Intent(context, JarvisHudService::class.java))
        }
    }"""

new_launcher = """val overlayLauncher = rememberLauncherForActivityResult(ActivityResultContracts.StartActivityForResult()) {
        hasOverlay = Settings.canDrawOverlays(context)
        if (hasOverlay) {
            try {
                ContextCompat.startForegroundService(context, Intent(context, JarvisHudService::class.java))
            } catch (e: Exception) {
                JarvisVoiceService.logState.value += "\\nHUD start failed: ${e.message}"
            }
        }
    }"""

if old_launcher in m:
    m = m.replace(old_launcher, new_launcher)
    print("patched overlayLauncher try-catch")
else:
    print("WARN: overlayLauncher pattern not found")

# 2b. Wrap startForegroundService in launchHud try-catch
old_hud_start = """if (Settings.canDrawOverlays(context)) {
            ContextCompat.startForegroundService(context, Intent(context, JarvisHudService::class.java))
            JarvisVoiceService.logState.value += "\\nHUD Starting..."
        }"""

new_hud_start = """if (Settings.canDrawOverlays(context)) {
            try {
                ContextCompat.startForegroundService(context, Intent(context, JarvisHudService::class.java))
                JarvisVoiceService.logState.value += "\\nHUD Starting..."
            } catch (e: Exception) {
                JarvisVoiceService.logState.value += "\\nHUD start failed: ${e.message}"
            }
        }"""

if old_hud_start in m:
    m = m.replace(old_hud_start, new_hud_start)
    print("patched launchHud try-catch")
else:
    print("WARN: launchHud pattern not found")

open(ma_path, "w", encoding="utf-8").write(m)
print("done")
