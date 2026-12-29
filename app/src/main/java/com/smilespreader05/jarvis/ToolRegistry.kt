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
            """{"type":"object","properties":{}}"""),
        ToolDef("save_memory", "Permanently remember a fact/key-value about the user, family, shop, or preference.",
            """{"type":"object","properties":{"key":{"type":"string"},"value":{"type":"string"}},"required":["key","value"]}"""),
        ToolDef("recall_memory", "Search or recall saved memories/facts by keyword. Pass empty query to list all.",
            """{"type":"object","properties":{"query":{"type":"string"}}}"""),
        ToolDef("forget_memory", "Delete a saved memory by key.",
            """{"type":"object","properties":{"key":{"type":"string"}},"required":["key"]}"""),
        ToolDef("add_hisab", "Add an income or expense entry to Dukaan/Hisab-Kitab ledger.",
            """{"type":"object","properties":{"type":{"type":"string","enum":["income","expense"]},"amount":{"type":"number"},"method":{"type":"string","enum":["cash","upi"]},"note":{"type":"string"}},"required":["type","amount"]}"""),
        ToolDef("get_hisab_balance", "Get live Hisab-Kitab net balance, total income, expense, cash and UPI breakdown, plus recent entries.",
            """{"type":"object","properties":{}}"""),
        ToolDef("export_backup", "Export ledger CSV or full JSON backup to Downloads/JARVIS folder.",
            """{"type":"object","properties":{"format":{"type":"string","enum":["csv","json"]}},"required":["format"]}"""),
        ToolDef("set_sos_phone", "Save trusted emergency contact number for SOS.",
            """{"type":"object","properties":{"phone":{"type":"string"}},"required":["phone"]}"""),
        ToolDef("sos_emergency", "Trigger Emergency SOS: send SMS and call trusted contact.",
            """{"type":"object","properties":{"message":{"type":"string"}}}"""),
        ToolDef("schedule_routine", "Schedule a one-time or repeating JARVIS reminder/routine.",
            """{"type":"object","properties":{"delay_seconds":{"type":"number"},"interval_minutes":{"type":"number"},"message":{"type":"string"}},"required":["message"]}"""),
        ToolDef("get_weather", "Get current weather for a city using wttr.in.",
            """{"type":"object","properties":{"city":{"type":"string"}},"required":["city"]}"""),
        ToolDef("get_news", "Get top 5 India news headlines.",
            """{"type":"object","properties":{}}"""),
        ToolDef("list_downloads", "List recent files in Downloads folder.",
            """{"type":"object","properties":{}}"""),
        ToolDef("read_download_file", "Read text content of a file in Downloads by name.",
            """{"type":"object","properties":{"name":{"type":"string"}},"required":["name"]}"""),
        ToolDef("get_location", "Get current GPS coordinates.",
            """{"type":"object","properties":{}}"""),
        ToolDef("read_sms", "Read recent SMS messages.",
            """{"type":"object","properties":{"limit":{"type":"number"}}}"""),
        ToolDef("read_calls", "Read recent call log entries.",
            """{"type":"object","properties":{"limit":{"type":"number"}}}"""),
        ToolDef("vibrate_pulse", "Trigger a short haptic vibration pulse.",
            """{"type":"object","properties":{"ms":{"type":"number"}}}"""),
        ToolDef("termux_run", "Run a shell command in Termux via com.termux.RUN_COMMAND.",
            """{"type":"object","properties":{"command":{"type":"string"}},"required":["command"]}"""),
        ToolDef("create_dynamic_skill", "Create a custom macro skill trigger -> tool action.",
            """{"type":"object","properties":{"trigger":{"type":"string"},"tool":{"type":"string"},"arg":{"type":"string"},"description":{"type":"string"}},"required":["trigger","tool","arg"]}"""),
        ToolDef("list_dynamic_skills", "List saved custom macro skills.",
            """{"type":"object","properties":{}}"""),
        ToolDef("simulate", "Launch an interactive visual simulator (HTML/Canvas) for ANY concept: human lung, heart, car engine, mechanical parts, chemical mixing/reactions, physics, etc.",
            """{"type":"object","properties":{"topic":{"type":"string"},"details":{"type":"string"}},"required":["topic"]}"""),
        ToolDef("explore_hologram", "Open a Tony Stark style interactive hologram explorer (zoom inside parts, exploded view) for ANY topic: human lung, heart, car engine, gears, mechanical parts, etc.",
            """{"type":"object","properties":{"topic":{"type":"string"},"details":{"type":"string"}},"required":["topic"]}"""),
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
