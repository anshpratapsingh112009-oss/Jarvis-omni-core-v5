package com.smilespreader05.jarvis

import android.content.Context

class ReflexBrain(context: Context) {
    val hardware = HardwareController(context.applicationContext)
    private val skills = DynamicSkillEngine(context.applicationContext)
    private val voiceLock = VoiceLockManager(context.applicationContext)
    data class ReflexResult(val handled: Boolean, val reply: String = "")

    fun process(raw: String): ReflexResult {
        val input = raw.trim()
        if (input.isEmpty()) return ReflexResult(false)
        val lower = input.lowercase()

        val verdict = AegisGuard.inspectCommand(input)
        if (verdict.blocked) return ReflexResult(true, "AEGIS ALERT (${verdict.severity}): ${verdict.reason}")
        skills.matchSkill(input)?.let { (tool, arg) -> return ReflexResult(true, ToolExecutor(hardware).execute(tool, arg)) }
        if (verdict.blocked) return ReflexResult(true, "AEGIS ALERT (${verdict.severity}): ${verdict.reason}")

        if (matchesAny(lower, "torch on", "flashlight on", "light on", "torch jalao", "batti jalao"))
            return ReflexResult(true, if (hardware.setTorch(true)) "Torch ON" else "Torch unavailable")
        if (matchesAny(lower, "torch off", "flashlight off", "light off", "torch band", "batti band"))
            return ReflexResult(true, if (hardware.setTorch(false)) "Torch OFF" else "Torch unavailable")
        if (matchesAny(lower, "battery", "batt", "charging", "charge kitna", "battery kitna"))
            return ReflexResult(true, hardware.getBatteryStatus())
        if (matchesAny(lower, "time", "samay", "kitne baje", "date", "tarikh"))
            return ReflexResult(true, hardware.getTimeDate())
        if (matchesAny(lower, "wifi status", "network status", "internet status"))
            return ReflexResult(true, hardware.getNetworkStatus())
        if (matchesAny(lower, "clear ram", "clean ram", "ram clean", "free memory"))
            return ReflexResult(true, hardware.cleanRam())
        if (lower == "balance" || lower == "hisab" || lower.contains("hisab balance") || lower.contains("kitna paisa") || lower.contains("total balance")) {
            return ReflexResult(true, ChronicleDb(hardware.appContext).getBalanceSummary())
        }

        return ReflexResult(false)
    }

    private fun matchesAny(text: String, vararg keys: String) = keys.any { text == it || text.contains(it) }
}
