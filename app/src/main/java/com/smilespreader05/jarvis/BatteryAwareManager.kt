package com.smilespreader05.jarvis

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
