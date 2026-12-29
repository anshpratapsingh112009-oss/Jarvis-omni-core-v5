termux = r'''package com.smilespreader05.jarvis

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
'''
open("app/src/main/java/com/smilespreader05/jarvis/TermuxBridge.kt", "w", encoding="utf-8").write(termux)

skills = r'''package com.smilespreader05.jarvis

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject

class DynamicSkillEngine(context: Context) {
    private val prefs = context.applicationContext
        .getSharedPreferences("jarvis_dynamic_skills", Context.MODE_PRIVATE)

    fun saveSkill(trigger: String, actionTool: String, actionArg: String, description: String): String {
        val key = trigger.trim().lowercase()
        if (key.isBlank()) return "Empty trigger"
        val raw = prefs.getString("skills_json", "[]") ?: "[]"
        val arr = try { JSONArray(raw) } catch (_: Exception) { JSONArray() }
        val obj = JSONObject()
            .put("trigger", key)
            .put("tool", actionTool.trim())
            .put("arg", actionArg.trim())
            .put("desc", description.trim())
            .put("ts", System.currentTimeMillis())
        var replaced = false
        for (i in 0 until arr.length()) {
            val item = arr.optJSONObject(i) ?: continue
            if (item.optString("trigger") == key) {
                arr.put(i, obj)
                replaced = true
                break
            }
        }
        if (!replaced) arr.put(obj)
        prefs.edit().putString("skills_json", arr.toString()).apply()
        return if (replaced) "Skill updated: $key -> $actionTool($actionArg)" else "Skill created: $key -> $actionTool($actionArg)"
    }

    fun matchSkill(userInput: String): Pair<String, String>? {
        val lower = userInput.trim().lowercase()
        val raw = prefs.getString("skills_json", "[]") ?: "[]"
        val arr = try { JSONArray(raw) } catch (_: Exception) { return null }
        for (i in 0 until arr.length()) {
            val o = arr.optJSONObject(i) ?: continue
            val trig = o.optString("trigger").lowercase()
            if (trig.isNotBlank() && lower == trig) {
                return o.optString("tool") to o.optString("arg")
            }
        }
        return null
    }

    fun listSkills(): String {
        val raw = prefs.getString("skills_json", "[]") ?: "[]"
        val arr = try { JSONArray(raw) } catch (_: Exception) { return "No skills" }
        if (arr.length() == 0) return "No dynamic skills yet. Say: create skill 'shop open' -> open whatsapp"
        val sb = StringBuilder()
        for (i in 0 until arr.length()) {
            val o = arr.optJSONObject(i) ?: continue
            sb.append("• '${o.optString("trigger")}' -> ${o.optString("tool")}(${o.optString("arg")})\n")
        }
        return sb.toString().trim()
    }
}
'''
open("app/src/main/java/com/smilespreader05/jarvis/DynamicSkillEngine.kt", "w", encoding="utf-8").write(skills)
print("wrote TermuxBridge + DynamicSkillEngine")
