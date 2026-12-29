package com.smilespreader05.jarvis

import android.app.ActivityManager
import android.content.*
import android.hardware.camera2.CameraCharacteristics
import android.hardware.camera2.CameraManager
import android.net.*
import android.os.*
import java.text.SimpleDateFormat
import java.util.*

class HardwareController(private val context: Context) {
    val appContext: Context get() = context
    private val cam = context.getSystemService(Context.CAMERA_SERVICE) as CameraManager
    private var torchId: String? = null
    private var torchOn = false

    private fun findTorchId(): String? {
        if (torchId != null) return torchId
        return try {
            cam.cameraIdList.firstOrNull { id ->
                cam.getCameraCharacteristics(id).get(CameraCharacteristics.FLASH_INFO_AVAILABLE) == true
            }?.also { torchId = it }
        } catch (e: Exception) { null }
    }

    fun setTorch(enable: Boolean): Boolean = try {
        val id = findTorchId() ?: return false
        cam.setTorchMode(id, enable)
        torchOn = enable; true
    } catch (e: Exception) { false }

    fun getBatteryStatus(): String {
        val i = context.registerReceiver(null, IntentFilter(Intent.ACTION_BATTERY_CHANGED)) ?: return "Battery unavailable"
        val lvl = i.getIntExtra(BatteryManager.EXTRA_LEVEL, -1)
        val sc = i.getIntExtra(BatteryManager.EXTRA_SCALE, 100)
        val pct = if (lvl >= 0 && sc > 0) (lvl * 100 / sc) else -1
        val temp = i.getIntExtra(BatteryManager.EXTRA_TEMPERATURE, 0) / 10f
        val st = i.getIntExtra(BatteryManager.EXTRA_STATUS, -1)
        val chg = st == BatteryManager.BATTERY_STATUS_CHARGING || st == BatteryManager.BATTERY_STATUS_FULL
        return "Battery: $pct% | ${if (chg) "Charging" else "Not charging"} | Temp: ${"%.1f".format(temp)}°C"
    }

    fun getTimeDate(): String =
        SimpleDateFormat("hh:mm a, EEE dd MMM yyyy", Locale.getDefault()).format(Date())

    fun getNetworkStatus(): String {
        val cm = context.getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
        val net = cm.activeNetwork ?: return "No network"
        val caps = cm.getNetworkCapabilities(net) ?: return "Network unavailable"
        return when {
            caps.hasTransport(NetworkCapabilities.TRANSPORT_WIFI) -> "Wi-Fi connected"
            caps.hasTransport(NetworkCapabilities.TRANSPORT_CELLULAR) -> "Mobile data connected"
            caps.hasTransport(NetworkCapabilities.TRANSPORT_ETHERNET) -> "Ethernet connected"
            else -> "Connected"
        }
    }

    fun openAppByName(q: String): String {
        val lower = q.trim().lowercase()
        val map = mapOf("whatsapp" to "com.whatsapp", "youtube" to "com.google.android.youtube",
            "chrome" to "com.android.chrome", "settings" to "com.android.settings",
            "camera" to "com.android.camera", "play store" to "com.android.vending",
            "termux" to "com.termux", "maps" to "com.google.android.apps.maps")
        map[lower]?.let { if (launchPkg(it)) return "Opened $q" }
        val pm = context.packageManager
        for (app in pm.getInstalledApplications(0)) {
            val label = pm.getApplicationLabel(app).toString()
            if (label.lowercase().contains(lower)) {
                if (launchPkg(app.packageName)) return "Opened $label"
            }
        }
        return "App '$q' not found"
    }

    private fun launchPkg(pkg: String): Boolean {
        val i = context.packageManager.getLaunchIntentForPackage(pkg) ?: return false
        i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        return try { context.startActivity(i); true } catch (e: Exception) { false }
    }

    fun openUrl(url: String): Boolean {
        val fixed = if (url.startsWith("http")) url else "https://$url"
        return try {
            context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(fixed)).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); true
        } catch (e: Exception) { false }
    }

    fun navigateMaps(dest: String): Boolean = try {
        context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("geo:0,0?q=${Uri.encode(dest)}")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); true
    } catch (e: Exception) { false }

    fun readClipboard(): String {
        val cm = context.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
        val clip = cm.primaryClip ?: return ""
        if (clip.itemCount == 0) return ""
        return clip.getItemAt(0).coerceToText(context).toString()
    }

    fun writeClipboard(text: String) {
        val cm = context.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
        cm.setPrimaryClip(ClipData.newPlainText("JARVIS", text))
    }

    fun cleanRam(): String {
        val am = context.getSystemService(Context.ACTIVITY_SERVICE) as ActivityManager
        val b = ActivityManager.MemoryInfo(); am.getMemoryInfo(b)
        try {
            for (a in context.packageManager.getInstalledApplications(0))
                if (a.packageName != context.packageName) am.killBackgroundProcesses(a.packageName)
        } catch (_: Exception) {}
        SystemClock.sleep(150)
        val a = ActivityManager.MemoryInfo(); am.getMemoryInfo(a)
        return "RAM Cleaned. Free: ${b.availMem / 1048576}MB -> ${a.availMem / 1048576}MB"
    }

    fun openSandbox(html: String = ""): Boolean {
        return try {
            val i = Intent(context, SandboxActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            i.putExtra("fullscreen", true)
            if (html.isNotBlank()) i.putExtra("html", html)
            context.startActivity(i)
            true
        } catch (e: Exception) { false }
    }

    fun openOcr(): Boolean {
        return try {
            context.startActivity(Intent(context, OcrActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            true
        } catch (e: Exception) { false }
    }

}