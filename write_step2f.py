files = {}

files["app/src/main/java/com/smilespreader05/jarvis/ToolRegistry.kt"] = '''package com.smilespreader05.jarvis

import org.json.JSONArray
import org.json.JSONObject

object ToolRegistry {

    data class ToolDef(val name: String, val description: String, val paramsJson: String)

    val tools: List<ToolDef> = listOf(
        ToolDef("set_torch", "Turn the phone flashlight/torch ON or OFF.",
            """{"type":"object","properties":{"state":{"type":"string","enum":["on","off"]}},"required":["state"]}"""),
        ToolDef("get_battery", "Get battery percentage, charging status and temperature.",
            """{"type":"object","properties":{}}"""),
        ToolDef("get_time", "Get current time and date.",
            """{"type":"object","properties":{}}"""),
        ToolDef("get_network", "Check Wi-Fi or mobile data connection status.",
            """{"type":"object","properties":{}}"""),
        ToolDef("open_app", "Open any installed Android app by name (whatsapp, youtube, chrome, settings).",
            """{"type":"object","properties":{"name":{"type":"string"}},"required":["name"]}"""),
        ToolDef("open_url", "Open a website URL in the default browser.",
            """{"type":"object","properties":{"url":{"type":"string"}},"required":["url"]}"""),
        ToolDef("navigate_maps", "Open Google Maps navigation to a place.",
            """{"type":"object","properties":{"destination":{"type":"string"}},"required":["destination"]}"""),
        ToolDef("read_clipboard", "Read text currently in clipboard.",
            """{"type":"object","properties":{}}"""),
        ToolDef("write_clipboard", "Copy given text into clipboard.",
            """{"type":"object","properties":{"text":{"type":"string"}},"required":["text"]}"""),
        ToolDef("clean_ram", "Free background RAM / clean memory.",
            """{"type":"object","properties":{}}""")
    )

    fun toGroqToolsJson(): JSONArray {
        val arr = JSONArray()
        for (t in tools) {
            val fn = JSONObject()
                .put("name", t.name)
                .put("description", t.description)
                .put("parameters", JSONObject(t.paramsJson))
            arr.put(JSONObject().put("type", "function").put("function", fn))
        }
        return arr
    }
}
'''

files["app/src/main/java/com/smilespreader05/jarvis/ToolExecutor.kt"] = '''package com.smilespreader05.jarvis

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
                else -> "Unknown tool: $name"
            }
        } catch (e: Exception) {
            "Tool error: ${e.message}"
        }
    }
}
'''

for name, content in files.items():
    with open(name, "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", name)
