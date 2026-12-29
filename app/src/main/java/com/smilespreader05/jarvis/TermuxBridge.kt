package com.smilespreader05.jarvis

import android.content.Context
import android.content.Intent

object TermuxBridge {
    private const val REQUESTED_ONCE_KEY = "termux_perm_hint_shown"

    fun runCommand(context: Context, command: String, background: Boolean = true): String {
        val cmd = command.trim()
        if (cmd.isBlank()) return "Empty Termux command"
        val prefs = context.getSharedPreferences("jarvis_termux", Context.MODE_PRIVATE)
        val showHint = !prefs.getBoolean(REQUESTED_ONCE_KEY, false)
        val intent = Intent("com.termux.RUN_COMMAND").apply {
            setPackage("com.termux")
            putExtra("com.termux.RUN_COMMAND_PATH", "/data/data/com.termux/files/usr/bin/bash")
            putExtra("com.termux.RUN_COMMAND_ARGUMENTS", arrayOf("-c", cmd))
            putExtra("com.termux.RUN_COMMAND_WORKDIR", "/data/data/com.termux/files/home")
            putExtra("com.termux.RUN_COMMAND_BACKGROUND", background)
        }
        return try {
            context.startService(intent)
            if (showHint) {
                prefs.edit().putBoolean(REQUESTED_ONCE_KEY, true).apply()
                "Termux command sent. If it fails once, add 'allow-external-apps = true' (uncommented) in ~/.termux/termux.properties"
            } else "Termux command sent"
        } catch (e: Exception) {
            "Termux bridge unavailable: ${e.message}"
        }
    }
}
