reg_path = "app/src/main/java/com/smilespreader05/jarvis/ToolRegistry.kt"
with open(reg_path, "r", encoding="utf-8") as f:
    reg = f.read()

new_tools = '''        ToolDef("scroll_screen", "Scroll the current screen up or down.",
            """{"type":"object","properties":{"direction":{"type":"string","enum":["up","down"]}},"required":["direction"]}"""),
        ToolDef("global_action", "Perform Android navigation: home, back, recents, notifications.",
            """{"type":"object","properties":{"action":{"type":"string","enum":["home","back","recents","notifications"]}},"required":["action"]}"""),
        ToolDef("click_text", "Find visible text or button on screen and tap it automatically.",
            """{"type":"object","properties":{"text":{"type":"string"}},"required":["text"]}"""),
        ToolDef("type_text", "Type text into the currently focused/editable input box.",
            """{"type":"object","properties":{"text":{"type":"string"}},"required":["text"]}"""),
        ToolDef("whatsapp_send", "Send a WhatsApp message automatically to a contact name or number.",
            """{"type":"object","properties":{"contact":{"type":"string"},"message":{"type":"string"}},"required":["contact","message"]}""")
'''

if "scroll_screen" not in reg:
    reg = reg.replace(
        '        ToolDef("clean_ram", "Free background RAM / clean memory.",\n            """{"type":"object","properties":{}}""")\n    )',
        '        ToolDef("clean_ram", "Free background RAM / clean memory.",\n            """{"type":"object","properties":{}}"""),\n' + new_tools + '    )'
    )
    with open(reg_path, "w", encoding="utf-8") as f:
        f.write(reg)
    print("updated ToolRegistry.kt")
else:
    print("ToolRegistry already has automation tools")

exe_path = "app/src/main/java/com/smilespreader05/jarvis/ToolExecutor.kt"
with open(exe_path, "r", encoding="utf-8") as f:
    exe = f.read()

new_cases = '''                "scroll_screen" -> {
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
'''

if "scroll_screen" not in exe:
    exe = exe.replace(
        '                "clean_ram" -> hardware.cleanRam()\n',
        '                "clean_ram" -> hardware.cleanRam()\n' + new_cases
    )
    with open(exe_path, "w", encoding="utf-8") as f:
        f.write(exe)
    print("updated ToolExecutor.kt")
else:
    print("ToolExecutor already has automation cases")
