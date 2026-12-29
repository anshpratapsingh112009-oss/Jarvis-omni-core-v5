package com.smilespreader05.jarvis

import android.content.Context
import android.content.SharedPreferences
import androidx.security.crypto.EncryptedSharedPreferences
import androidx.security.crypto.MasterKey

class VaultManager(context: Context) {
    private val prefs: SharedPreferences = createSafePrefs(context.applicationContext)

    private fun createSafePrefs(ctx: Context): SharedPreferences {
        return try {
            val mk = MasterKey.Builder(ctx).setKeyScheme(MasterKey.KeyScheme.AES256_GCM).build()
            EncryptedSharedPreferences.create(
                ctx, "jarvis_secure_vault", mk,
                EncryptedSharedPreferences.PrefKeyEncryptionScheme.AES256_SIV,
                EncryptedSharedPreferences.PrefValueEncryptionScheme.AES256_GCM
            )
        } catch (e: Exception) {
            ctx.getSharedPreferences("jarvis_fallback_vault", Context.MODE_PRIVATE)
        }
    }

    fun saveApiKeys(groqKey: String, geminiKey: String) {
        prefs.edit().putString(KEY_GROQ, groqKey.trim()).putString(KEY_GEMINI, geminiKey.trim()).apply()
    }

    fun getGroqKeys(): List<String> =
        (prefs.getString(KEY_GROQ, "") ?: "")
            .split(Regex("[,\\n;\\s]+"))
            .map { it.trim() }
            .filter { it.isNotBlank() }

    fun getGeminiKeys(): List<String> =
        (prefs.getString(KEY_GEMINI, "") ?: "")
            .split(Regex("[,\\n;\\s]+"))
            .map { it.trim() }
            .filter { it.isNotBlank() }

    fun getGroqKey(): String = getGroqKeys().firstOrNull() ?: ""
    fun getGeminiKey(): String = getGeminiKeys().firstOrNull() ?: ""
    fun hasAnyKey(): Boolean = getGroqKeys().isNotEmpty() || getGeminiKeys().isNotEmpty()

    fun setTrustedSosPhone(phone: String) {
        prefs.edit().putString("trusted_sos_phone", phone.trim()).apply()
    }

    fun getTrustedSosPhone(): String = prefs.getString("trusted_sos_phone", "") ?: ""

    companion object {
        private const val KEY_GROQ = "groq_api_key"
        private const val KEY_GEMINI = "gemini_api_key"
    }
}
