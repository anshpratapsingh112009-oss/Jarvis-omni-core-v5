hw = "app/src/main/java/com/smilespreader05/jarvis/HardwareController.kt"
with open(hw, "r", encoding="utf-8") as f:
    s = f.read()
if "fun openSandbox" not in s:
    add = '''
    fun openSandbox(html: String = ""): Boolean {
        return try {
            val i = Intent(context, SandboxActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            if (html.isNotBlank()) i.putExtra("html", html)
            context.startActivity(i)
            true
        } catch (e: Exception) { false }
    }

    fun openOcr(): Boolean {
        return try {
            context.startActivity(Intent(context, OcrActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            true
        } catch (e: Exception) { false }
    }
'''
    s = s.rstrip()
    idx = s.rfind("}")
    s = s[:idx] + add + "\n}"
    with open(hw, "w", encoding="utf-8") as f:
        f.write(s)
    print("patched HardwareController openSandbox/openOcr")
else:
    print("HardwareController already patched")

reg = "app/src/main/java/com/smilespreader05/jarvis/ToolRegistry.kt"
with open(reg, "r", encoding="utf-8") as f:
    s = f.read()
if "scan_url" not in s:
    marker = "    )\n\n    fun toGroqToolsJson"
    tools_add = '''        ToolDef("scan_url", "Scan a URL for phishing or malware risk using Aegis.",
            """{"type":"object","properties":{"url":{"type":"string"}},"required":["url"]}"""),
        ToolDef("open_sandbox", "Open in-app HTML/CSS/JS live sandbox preview.",
            """{"type":"object","properties":{"html":{"type":"string"}}}"""),
        ToolDef("open_ocr", "Open camera OCR scanner to read text from images.",
            """{"type":"object","properties":{}}""")
'''
    pos = s.find(marker)
    if pos != -1:
        prefix = s[:pos].rstrip()
        if not prefix.endswith(","):
            prefix += ","
        s = prefix + "\n" + tools_add + marker + s[pos + len(marker):]
        with open(reg, "w", encoding="utf-8") as f:
            f.write(s)
        print("patched ToolRegistry")
    else:
        print("ToolRegistry marker not found")
else:
    print("ToolRegistry already patched")

exe = "app/src/main/java/com/smilespreader05/jarvis/ToolExecutor.kt"
with open(exe, "r", encoding="utf-8") as f:
    s = f.read()
if '"scan_url"' not in s:
    cases = '''                "scan_url" -> {
                    val url = args.optString("url")
                    val v = AegisGuard.inspectUrl(url)
                    if (v.blocked) "AEGIS ${v.severity}: ${v.reason}" else "URL looks safe"
                }
                "open_sandbox" -> {
                    val html = args.optString("html", "")
                    if (hardware.openSandbox(html)) "Sandbox opened" else "Failed to open sandbox"
                }
                "open_ocr" -> if (hardware.openOcr()) "OCR scanner opened" else "Failed to open OCR"
'''
    s = s.replace('                else -> "Unknown tool: $name"', cases + '                else -> "Unknown tool: $name"')
    with open(exe, "w", encoding="utf-8") as f:
        f.write(s)
    print("patched ToolExecutor")
else:
    print("ToolExecutor already patched")
