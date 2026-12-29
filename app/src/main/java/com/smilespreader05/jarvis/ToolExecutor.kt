package com.smilespreader05.jarvis

import org.json.JSONObject

class ToolExecutor(private val hardware: HardwareController) {
    private val chronicle by lazy { ChronicleDb(hardware.appContext) }
    private val backup by lazy { BackupExporter(hardware.appContext) }
    private val sos by lazy { SosManager(hardware.appContext) }
    private val briefing by lazy { WebBriefing() }
    private val fileHelper by lazy { FileManagerHelper(hardware.appContext) }
    private val adv by lazy { AdvancedHardwareHelper(hardware.appContext) }
    private val skills by lazy { DynamicSkillEngine(hardware.appContext) }
    private val simEngine by lazy { SimulationEngine(VaultManager(hardware.appContext)) }
    private val holoEngine by lazy { HologramEngine(VaultManager(hardware.appContext)) }
    fun memoryContext(): android.content.Context = hardware.appContext

    fun execute(name: String, argsJson: String): String {
        return try {
            val args = if (argsJson.isBlank()) JSONObject() else JSONObject(argsJson)
            when (name) {
                "set_torch" -> {
                    val state = args.optString("state", "off").lowercase()
                    val ok = hardware.setTorch(state == "on")
                    if (ok) "Torch ${state.uppercase()}" else "Torch control failed"
                }
                "get_battery" -> hardware.getBatteryStatus()
                "get_time" -> hardware.getTimeDate()
                "get_network" -> hardware.getNetworkStatus()
                "open_app" -> hardware.openAppByName(args.optString("name"))
                "open_url" -> {
                    val url = args.optString("url")
                    val v = AegisGuard.inspectUrl(url)
                    if (v.blocked) "AEGIS blocked (${v.severity}): ${v.reason}"
                    else if (hardware.openUrl(url)) "Opened $url" else "No browser found"
                }
                "navigate_maps" -> {
                    val dest = args.optString("destination")
                    if (hardware.navigateMaps(dest)) "Navigating to $dest" else "Maps unavailable"
                }
                "read_clipboard" -> hardware.readClipboard().ifBlank { "Clipboard empty" }
                "write_clipboard" -> {
                    hardware.writeClipboard(args.optString("text"))
                    "Copied to clipboard"
                }
                "clean_ram" -> hardware.cleanRam()
                "scroll_screen" -> {
                    val svc = JarvisAccessibilityService.instance
                        ?: return "Accessibility service OFF. Enable Settings > Accessibility > JARVIS Ghost Automation."
                    svc.performScroll(args.optString("direction", "down"))
                }
                "global_action" -> {
                    val svc = JarvisAccessibilityService.instance
                        ?: return "Accessibility service OFF. Enable in Settings > Accessibility."
                    svc.performGlobal(args.optString("action", "home"))
                }
                "click_text" -> {
                    val svc = JarvisAccessibilityService.instance
                        ?: return "Accessibility service OFF. Enable in Settings > Accessibility."
                    svc.clickByText(args.optString("text"))
                }
                "type_text" -> {
                    val svc = JarvisAccessibilityService.instance
                        ?: return "Accessibility service OFF. Enable in Settings > Accessibility."
                    svc.typeIntoFocused(args.optString("text"))
                }
                "whatsapp_send" -> {
                    val svc = JarvisAccessibilityService.instance
                        ?: return "Accessibility service OFF. Enable in Settings > Accessibility."
                    svc.whatsAppAutoSend(args.optString("contact"), args.optString("message"))
                }
                "scan_url" -> {
                    val url = args.optString("url")
                    val v = AegisGuard.inspectUrl(url)
                    if (v.blocked) "AEGIS ${v.severity}: ${v.reason}" else "URL looks safe"
                }
                "open_sandbox" -> {
                    val html = args.optString("html", "")
                    if (hardware.openSandbox(html)) "Sandbox opened" else "Failed to open sandbox"
                }
                "open_ocr" -> if (hardware.openOcr()) "OCR scanner opened" else "Failed to open OCR"
                "save_memory" -> chronicle.rememberFact(args.optString("key"), args.optString("value"))
                "recall_memory" -> {
                    val q = args.optString("query", "").trim()
                    if (q.isBlank()) chronicle.allMemoriesText(30) else chronicle.searchMemories(q)
                }
                "forget_memory" -> chronicle.forgetFact(args.optString("key"))
                "add_hisab" -> {
                    val amt = args.optDouble("amount", 0.0)
                    val type = args.optString("type", "expense")
                    val method = args.optString("method", "cash")
                    val note = args.optString("note", "")
                    chronicle.addLedger(type, amt, method, note)
                }
                "get_hisab_balance" -> {
                    val bal = chronicle.getBalanceSummary()
                    val recent = chronicle.recentLedger(8)
                    "$bal\nRecent:\n$recent"
                }
                "export_backup" -> {
                    val fmt = args.optString("format", "csv").lowercase()
                    if (fmt == "json") backup.exportFullJson(chronicle)
                    else backup.exportLedgerCsv(chronicle)
                }
                "set_sos_phone" -> {
                    VaultManager(hardware.appContext).setTrustedSosPhone(args.optString("phone"))
                    "SOS contact saved"
                }
                "sos_emergency" -> {
                    val phone = VaultManager(hardware.appContext).getTrustedSosPhone()
                    val msg = args.optString("message", "JARVIS SOS: Emergency assistance needed.")
                    sos.triggerSos(phone, msg)
                }
                "schedule_routine" -> {
                    val msg = args.optString("message", "JARVIS Reminder")
                    val delay = args.optLong("delay_seconds", 10L)
                    val interval = args.optLong("interval_minutes", 0L)
                    RoutineScheduler.schedule(hardware.appContext, delay, interval, msg)
                }
                "get_weather" -> briefing.getWeather(args.optString("city", "Delhi"))
                "get_news" -> briefing.getNewsHeadlines()
                "list_downloads" -> fileHelper.listDownloads()
                "read_download_file" -> fileHelper.readDownloadsFile(args.optString("name"))
                "get_location" -> adv.getLocation()
                "read_sms" -> adv.readRecentSms(args.optInt("limit", 5))
                "read_calls" -> adv.readRecentCalls(args.optInt("limit", 5))
                "vibrate_pulse" -> adv.vibratePulse(args.optLong("ms", 80L))
                "termux_run" -> TermuxBridge.runCommand(hardware.appContext, args.optString("command"))
                "create_dynamic_skill" -> skills.saveSkill(
                    args.optString("trigger"), args.optString("tool"),
                    args.optString("arg"), args.optString("description", "")
                )
                "list_dynamic_skills" -> skills.listSkills()
                "simulate" -> {
                    val topic = args.optString("topic")
                    val details = args.optString("details", "")
                    val res = simEngine.generateCustomWithLlm(topic, details)
                    hardware.openSandbox(res.html)
                    res.summary
                }
                "explore_hologram" -> {
                    val topic = args.optString("topic")
                    val details = args.optString("details", "")
                    val res = holoEngine.generateCustom(topic, details)
                    hardware.openSandbox(res.html)
                    res.summary
                }
                else -> "Unknown tool: $name"
            }
        } catch (e: Exception) {
            "Tool error: ${e.message}"
        }
    }
}
