path = "app/src/main/java/com/smilespreader05/jarvis/JarvisHudService.kt"
with open(path, "r", encoding="utf-8") as f:
    s = f.read()

missing_imports = """import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.runtime.collectAsState
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
"""
if "import androidx.compose.ui.unit.dp" not in s:
    s = s.replace("import kotlinx.coroutines.*\n", "import kotlinx.coroutines.*\n" + missing_imports)

tail = '''
    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int = START_STICKY

    override fun onDestroy() {
        try { waveDetector?.stop() } catch (_: Exception) {}
        try { rootLayout?.let { wm.removeView(it) } } catch (_: Exception) {}
        hudOwner.destroy()
        scope.cancel()
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null

    private fun createChannel() {
        val ch = NotificationChannel(CH_ID, "JARVIS HUD", NotificationManager.IMPORTANCE_LOW)
        getSystemService(NotificationManager::class.java).createNotificationChannel(ch)
    }

    private fun ensureForeground() {
        val openPi = PendingIntent.getActivity(this, 3, Intent(this, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE)
        val notif: Notification = NotificationCompat.Builder(this, CH_ID)
            .setContentTitle("JARVIS HUD Active")
            .setContentText("Arc Reactor floating overlay")
            .setSmallIcon(android.R.drawable.ic_menu_compass)
            .setOngoing(true)
            .setContentIntent(openPi)
            .build()
        if (Build.VERSION.SDK_INT >= 34) {
            startForeground(NOTIF_ID, notif, ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE)
        } else {
            startForeground(NOTIF_ID, notif)
        }
    }

    private class HudLifecycleOwner : LifecycleOwner, ViewModelStoreOwner, SavedStateRegistryOwner {
        private val registry = LifecycleRegistry(this)
        private val store = ViewModelStore()
        private val controller = SavedStateRegistryController.create(this)

        init {
            controller.performRestore(null)
            registry.currentState = Lifecycle.State.RESUMED
        }
        override val lifecycle: Lifecycle get() = registry
        override val viewModelStore: ViewModelStore get() = store
        override val savedStateRegistry: SavedStateRegistry get() = controller.savedStateRegistry
        fun destroy() {
            registry.currentState = Lifecycle.State.DESTROYED
            store.clear()
        }
    }
}
'''
if "class HudLifecycleOwner" not in s:
    s = s.rstrip()
    if s.endswith("}"):
        s = s[:-1] + tail
    else:
        s += tail
with open(path, "w", encoding="utf-8") as f:
    f.write(s)
print("patched JarvisHudService.kt")
