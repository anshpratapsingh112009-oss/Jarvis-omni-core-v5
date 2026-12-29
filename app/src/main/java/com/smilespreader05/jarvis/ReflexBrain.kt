package com.smilespreader05.jarvis

import android.content.Context

class ReflexBrain(context: Context) {
    val hardware = HardwareController(context.applicationContext)
    private val skills = DynamicSkillEngine(context.applicationContext)
    private val voiceLock = VoiceLockManager(context.applicationContext)
    private val battery = BatteryAwareManager(context.applicationContext)
    private val simEngine = SimulationEngine(VaultManager(context.applicationContext))
    private val holoEngine = HologramEngine(VaultManager(context.applicationContext))

    data class ReflexResult(
        val handled: Boolean,
        val reply: String = ""
    )

    fun process(rawInput: String): ReflexResult {
        val input = rawInput.trim()
        if (input.isEmpty()) return ReflexResult(false)
        val lower = input.lowercase()

        // 1. Aegis Guard check
        val verdict = AegisGuard.inspectCommand(input)
        if (verdict.blocked) {
            return ReflexResult(true, "AEGIS ALERT (${verdict.severity}): ${verdict.reason}")
        }

        // Instant 0ms offline Hologram / Simulator for known topics
        if (lower.contains("hologram") || lower.contains("simulat") ||
            lower.contains("mix karo") || lower.contains("mix kar") ||
            lower.contains("reaction") || lower.contains("lung") ||
            lower.contains("engine") || lower.contains("heart") ||
            lower.contains("gear")
        ) {
            val holo = holoEngine.tryLocal(input)
            if (holo != null) {
                hardware.openSandbox(holo.html)
                return ReflexResult(true, holo.summary)
            }
            val sim = simEngine.tryLocal(input, input)
            if (sim != null) {
                hardware.openSandbox(sim.html)
                return ReflexResult(true, sim.summary)
            }
        }

        // 2. Voice Lock commands
        val vlockOn = Regex("""^voice\s*lock\s*on\s+(.+)$""", RegexOption.IGNORE_CASE).find(input)
        if (vlockOn != null) {
            return ReflexResult(true, voiceLock.enableWithPassphrase(vlockOn.groupValues[1]))
        }
        if (lower == "voice lock off" || lower == "disable voice lock") {
            return ReflexResult(true, voiceLock.disable())
        }

        // 3. Dynamic Skills match
        skills.matchSkill(input)?.let { (tool, arg) ->
            return ReflexResult(true, ToolExecutor(hardware).execute(tool, arg))
        }
        if (lower == "list skills" || lower == "show skills") {
            return ReflexResult(true, skills.listSkills())
        }

        // 4. Battery / Low Power Mode
        if (matchesAny(lower, "low power mode", "battery mode", "low power")) {
            return ReflexResult(
                true,
                "Battery ${battery.currentBatteryPct()}% | LowPower=${battery.isLowPowerMode()}"
            )
        }

        // 5. Torch ON / OFF
        if (matchesAny(lower, "torch on", "flashlight on", "light on", "torch jalao", "batti jalao", "light jalao")) {
            val ok = hardware.setTorch(true)
            return ReflexResult(true, if (ok) "Torch ON" else "Torch control unavailable")
        }
        if (matchesAny(lower, "torch off", "flashlight off", "light off", "torch band", "batti band", "bujhao")) {
            val ok = hardware.setTorch(false)
            return ReflexResult(true, if (ok) "Torch OFF" else "Torch control unavailable")
        }

        // 6. Battery status
        if (matchesAny(lower, "battery", "batt", "charging", "battery status", "battery kitna", "charge kitna")) {
            return ReflexResult(true, hardware.getBatteryStatus())
        }

        // 7. Time / Date
        if (matchesAny(lower, "time", "samay", "kitne baje", "date", "aaj ki tarikh", "today date")) {
            return ReflexResult(true, hardware.getTimeDate())
        }

        // 8. Network / WiFi
        if (matchesAny(lower, "wifi status", "network status", "internet status", "wifi", "network check")) {
            return ReflexResult(true, hardware.getNetworkStatus())
        }

        // 9. RAM Clean
        if (matchesAny(lower, "clear ram", "clean ram", "ram saaf", "free memory", "ram clean")) {
            return ReflexResult(true, hardware.cleanRam())
        }

        // 10. Offline Hisab Balance
        if (lower == "balance" || lower == "hisab" || lower.contains("hisab balance") ||
            lower.contains("kitna paisa") || lower.contains("total balance")
        ) {
            return ReflexResult(true, ChronicleDb(hardware.appContext).getBalanceSummary())
        }

        // 11. Read Clipboard
        if (matchesAny(lower, "read clipboard", "clipboard padho", "clipboard")) {
            val txt = hardware.readClipboard()
            return ReflexResult(true, if (txt.isBlank()) "Clipboard empty" else "Clipboard: $txt")
        }

        // 12. Write Clipboard
        val writeClipMatch = Regex("""(?:clipboard me likho|copy to clipboard|write clipboard)\s+(.+)""", RegexOption.IGNORE_CASE)
            .find(input)
        if (writeClipMatch != null) {
            val valToCopy = writeClipMatch.groupValues[1].trim()
            hardware.writeClipboard(valToCopy)
            return ReflexResult(true, "Copied to clipboard: $valToCopy")
        }

        // 13. Navigate Maps
        val mapMatch = Regex("""(?:navigate to|maps me|raasta batao|navigate)\s+(.+)""", RegexOption.IGNORE_CASE)
            .find(input)
        if (mapMatch != null) {
            val dest = mapMatch.groupValues[1].trim()
            val ok = hardware.navigateMaps(dest)
            return ReflexResult(true, if (ok) "Navigating to $dest" else "Maps app unavailable")
        }

        // 14. Open URL
        val urlCmd = Regex("""(?:open url|open website|website kholo|open)\s+(https?://\S+|www\.\S+|\S+\.(?:com|in|org|net|apk)\S*)""", RegexOption.IGNORE_CASE)
            .find(input)
        if (urlCmd != null) {
            val url = urlCmd.groupValues[1]
            val urlVerdict = AegisGuard.inspectUrl(url)
            if (urlVerdict.blocked) {
                return ReflexResult(true, "AEGIS ALERT (${urlVerdict.severity}): ${urlVerdict.reason}")
            }
            val ok = hardware.openUrl(url)
            return ReflexResult(true, if (ok) "Opening $url" else "No browser found")
        }

        // 15. Open App
        val openAppMatch = Regex("""^(?:open|kholo|launch|start)\s+(.+)$""", RegexOption.IGNORE_CASE).find(input)
            ?: Regex("""^(.+?)\s+(?:kholo|open karo|launch karo)$""", RegexOption.IGNORE_CASE).find(input)
        if (openAppMatch != null) {
            val appName = openAppMatch.groupValues[1].trim()
            if (!appName.startsWith("http") && !appName.contains("url")) {
                return ReflexResult(true, hardware.openAppByName(appName))
            }
        }

        return ReflexResult(false)
    }

    private fun matchesAny(text: String, vararg keys: String): Boolean {
        return keys.any { text == it || text.contains(it) }
    }
}
