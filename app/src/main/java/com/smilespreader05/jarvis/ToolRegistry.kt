package com.smilespreader05.jarvis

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
            """{"type":"object","properties":{}}"""),
        ToolDef("scroll_screen", "Scroll the current screen up or down.",
            """{"type":"object","properties":{"direction":{"type":"string","enum":["up","down"]}},"required":["direction"]}"""),
        ToolDef("global_action", "Perform Android navigation: home, back, recents, notifications.",
            """{"type":"object","properties":{"action":{"type":"string","enum":["home","back","recents","notifications"]}},"required":["action"]}"""),
        ToolDef("click_text", "Find visible text or button on screen and tap it automatically.",
            """{"type":"object","properties":{"text":{"type":"string"}},"required":["text"]}"""),
        ToolDef("type_text", "Type text into the currently focused/editable input box.",
            """{"type":"object","properties":{"text":{"type":"string"}},"required":["text"]}"""),
        ToolDef("whatsapp_send", "Send a WhatsApp message automatically to a contact name or number.",
            """{"type":"object","properties":{"contact":{"type":"string"},"message":{"type":"string"}},"required":["contact","message"]}"""),
        ToolDef("scan_url", "Scan a URL for phishing or malware risk using Aegis.",
            """{"type":"object","properties":{"url":{"type":"string"}},"required":["url"]}"""),
        ToolDef("open_sandbox", "Open in-app HTML/CSS/JS live sandbox preview.",
            """{"type":"object","properties":{"html":{"type":"string"}}}"""),
        ToolDef("open_ocr", "Open camera OCR scanner to read text from images.",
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
