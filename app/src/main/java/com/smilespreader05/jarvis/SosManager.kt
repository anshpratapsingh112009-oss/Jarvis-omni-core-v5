package com.smilespreader05.jarvis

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
