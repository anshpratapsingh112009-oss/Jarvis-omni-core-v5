package com.smilespreader05.jarvis

import org.json.JSONObject

class ToolExecutor(private val hardware: HardwareController) {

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
                else -> "Unknown tool: $name"
            }
        } catch (e: Exception) {
            "Tool error: ${e.message}"
        }
    }
}
