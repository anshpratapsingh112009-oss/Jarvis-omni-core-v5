adv = r'''package com.smilespreader05.jarvis

import android.Manifest
import android.annotation.SuppressLint
import android.content.Context
import android.content.pm.PackageManager
import android.database.Cursor
import android.location.LocationManager
import android.os.BatteryManager
import android.os.Build
import android.os.VibrationEffect
import android.os.Vibrator
import android.os.VibratorManager
import android.provider.CallLog
import android.provider.Telephony
import androidx.core.content.ContextCompat

class AdvancedHardwareHelper(private val context: Context) {

    private fun hasPerm(p: String): Boolean =
        ContextCompat.checkSelfPermission(context, p) == PackageManager.PERMISSION_GRANTED

    @SuppressLint("MissingPermission")
    fun getLocation(): String {
        if (!hasPerm(Manifest.permission.ACCESS_FINE_LOCATION) &&
            !hasPerm(Manifest.permission.ACCESS_COARSE_LOCATION)
        ) return "Location permission missing"
        return try {
            val lm = context.getSystemService(Context.LOCATION_SERVICE) as LocationManager
            val providers = listOf(LocationManager.GPS_PROVIDER, LocationManager.NETWORK_PROVIDER)
            var best: android.location.Location? = null
            for (p in providers) {
                if (lm.isProviderEnabled(p)) {
                    val loc = lm.getLastKnownLocation(p)
                    if (loc != null && (best == null || loc.time > best.time)) best = loc
                }
            }
            if (best == null) "Location unavailable (open Maps once or wait for GPS lock)"
            else "Lat: ${"%.5f".format(best.latitude)}, Lng: ${"%.5f".format(best.longitude)} (acc ${"%.0f".format(best.accuracy)}m)"
        } catch (e: Exception) {
            "Location error: ${e.message}"
        }
    }

    fun readRecentSms(limit: Int = 5): String {
        if (!hasPerm(Manifest.permission.READ_SMS)) return "SMS permission missing"
        val sb = StringBuilder()
        return try {
            context.contentResolver.query(
                Telephony.Sms.CONTENT_URI,
                arrayOf(Telephony.Sms.ADDRESS, Telephony.Sms.BODY, Telephony.Sms.DATE),
                null, null, "${Telephony.Sms.DATE} DESC"
            )?.use { c: Cursor ->
                var count = 0
                while (c.moveToNext() && count < limit) {
                    val addr = c.getString(0) ?: "?"
                    val body = c.getString(1) ?: ""
                    sb.append("• $addr: ${body.take(90)}\n")
                    count++
                }
            }
            if (sb.isBlank()) "No SMS found" else sb.toString().trim()
        } catch (e: Exception) {
            "SMS read error: ${e.message}"
        }
    }

    fun readRecentCalls(limit: Int = 5): String {
        if (!hasPerm(Manifest.permission.READ_CALL_LOG)) return "Call log permission missing"
        val sb = StringBuilder()
        return try {
            context.contentResolver.query(
                CallLog.Calls.CONTENT_URI,
                arrayOf(CallLog.Calls.NUMBER, CallLog.Calls.TYPE, CallLog.Calls.DURATION),
                null, null, "${CallLog.Calls.DATE} DESC"
            )?.use { c ->
                var count = 0
                while (c.moveToNext() && count < limit) {
                    val num = c.getString(0) ?: "?"
                    val type = when (c.getInt(1)) {
                        CallLog.Calls.INCOMING_TYPE -> "IN"
                        CallLog.Calls.OUTGOING_TYPE -> "OUT"
                        CallLog.Calls.MISSED_TYPE -> "MISSED"
                        else -> "?"
                    }
                    val dur = c.getInt(2)
                    sb.append("• $num [$type] ${dur}s\n")
                    count++
                }
            }
            if (sb.isBlank()) "No call logs" else sb.toString().trim()
        } catch (e: Exception) {
            "Call log error: ${e.message}"
        }
    }

    @Suppress("DEPRECATION")
    fun vibratePulse(ms: Long = 80): String {
        return try {
            val vib = if (Build.VERSION.SDK_INT >= 31) {
                val vm = context.getSystemService(Context.VIBRATOR_MANAGER_SERVICE) as VibratorManager
                vm.defaultVibrator
            } else {
                context.getSystemService(Context.VIBRATOR_SERVICE) as Vibrator
            }
            if (Build.VERSION.SDK_INT >= 26) {
                vib.vibrate(VibrationEffect.createOneShot(ms, VibrationEffect.DEFAULT_AMPLITUDE))
            } else vib.vibrate(ms)
            "Haptic pulse"
        } catch (_: Exception) { "Haptic unavailable" }
    }
}
'''
open("app/src/main/java/com/smilespreader05/jarvis/AdvancedHardwareHelper.kt", "w", encoding="utf-8").write(adv)

bat = r'''package com.smilespreader05.jarvis

import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.os.BatteryManager

class BatteryAwareManager(private val context: Context) {
    fun currentBatteryPct(): Int {
        val i = context.registerReceiver(null, IntentFilter(Intent.ACTION_BATTERY_CHANGED)) ?: return 100
        val lvl = i.getIntExtra(BatteryManager.EXTRA_LEVEL, 100)
        val sc = i.getIntExtra(BatteryManager.EXTRA_SCALE, 100)
        return if (sc > 0) lvl * 100 / sc else lvl
    }

    fun isCharging(): Boolean {
        val i = context.registerReceiver(null, IntentFilter(Intent.ACTION_BATTERY_CHANGED)) ?: return false
        val st = i.getIntExtra(BatteryManager.EXTRA_STATUS, -1)
        return st == BatteryManager.BATTERY_STATUS_CHARGING || st == BatteryManager.BATTERY_STATUS_FULL
    }

    fun isLowPowerMode(): Boolean = currentBatteryPct() <= 20 && !isCharging()
}
'''
open("app/src/main/java/com/smilespreader05/jarvis/BatteryAwareManager.kt", "w", encoding="utf-8").write(bat)
print("wrote AdvancedHardwareHelper + BatteryAwareManager")
