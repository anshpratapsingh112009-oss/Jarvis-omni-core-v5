# 1. JarvisQsTileService.kt
qs = r'''package com.smilespreader05.jarvis

import android.content.Intent
import android.service.quicksettings.Tile
import android.service.quicksettings.TileService
import androidx.core.content.ContextCompat

class JarvisQsTileService : TileService() {
    override fun onClick() {
        super.onClick()
        try {
            val i = Intent(this, JarvisHudService::class.java)
            ContextCompat.startForegroundService(this, i)
        } catch (_: Exception) {}
    }

    override fun onStartListening() {
        super.onStartListening()
        qsTile?.state = Tile.STATE_ACTIVE
        qsTile?.updateTile()
    }
}
'''
open("app/src/main/java/com/smilespreader05/jarvis/JarvisQsTileService.kt", "w", encoding="utf-8").write(qs)

# 2. SosManager.kt
sos = r'''package com.smilespreader05.jarvis

import android.content.Context
import android.content.Intent
import android.net.Uri
import android.telephony.SmsManager

class SosManager(private val context: Context) {

    fun triggerSos(phone: String, message: String): String {
        val p = phone.trim()
        if (p.isBlank()) return "No SOS number saved. Say: set my emergency contact to <number>"
        return try {
            val sms = SmsManager.getDefault()
            sms.sendTextMessage(p, null, message, null, null)
            val callIntent = Intent(Intent.ACTION_CALL, Uri.parse("tel:$p"))
            callIntent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            try { context.startActivity(callIntent) } catch (_: Exception) {}
            "SOS SMS sent to $p and calling now"
        } catch (e: Exception) {
            "SOS failed (check SMS/Call permission): ${e.message}"
        }
    }
}
'''
open("app/src/main/java/com/smilespreader05/jarvis/SosManager.kt", "w", encoding="utf-8").write(sos)

# 3. Patch VaultManager with trusted SOS phone
vp = "app/src/main/java/com/smilespreader05/jarvis/VaultManager.kt"
v = open(vp, encoding="utf-8").read()
if "setTrustedSosPhone" not in v:
    add = '''    fun setTrustedSosPhone(phone: String) {
        prefs.edit().putString("trusted_sos_phone", phone.trim()).apply()
    }

    fun getTrustedSosPhone(): String = prefs.getString("trusted_sos_phone", "") ?: ""

'''
    v = v.replace("    companion object {", add + "    companion object {")
    open(vp, "w", encoding="utf-8").write(v)
print("Step 8a done")
