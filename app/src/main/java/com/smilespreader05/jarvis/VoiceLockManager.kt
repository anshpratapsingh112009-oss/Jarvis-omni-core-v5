package com.smilespreader05.jarvis

import android.content.Context

class VoiceLockManager(context: Context) {
    private val prefs = context.applicationContext
        .getSharedPreferences("jarvis_voice_lock", Context.MODE_PRIVATE)

    fun enableWithPassphrase(passphrase: String): String {
        val p = passphrase.trim().lowercase()
        if (p.length < 3) return "Passphrase too short"
        prefs.edit().putBoolean("enabled", true).putString("phrase", p).apply()
        return "Voice Lock enabled with passphrase '$p'"
    }

    fun disable(): String {
        prefs.edit().putBoolean("enabled", false).apply()
        return "Voice Lock disabled"
    }

    fun isEnabled(): Boolean = prefs.getBoolean("enabled", false)

    fun verify(text: String): Boolean {
        if (!isEnabled()) return true
        val phrase = prefs.getString("phrase", "") ?: ""
        if (phrase.isBlank()) return true
        return text.lowercase().contains(phrase)
    }

    fun stripPassphrase(text: String): String {
        if (!isEnabled()) return text
        val phrase = prefs.getString("phrase", "") ?: return text
        return text.replace(phrase, "", ignoreCase = true).trim()
    }
}
