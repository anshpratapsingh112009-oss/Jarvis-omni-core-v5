package com.smilespreader05.jarvis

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
