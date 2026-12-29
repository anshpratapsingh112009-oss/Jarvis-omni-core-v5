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
