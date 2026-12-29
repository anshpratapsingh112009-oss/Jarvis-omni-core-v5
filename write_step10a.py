import json

# 1. ota_patch.json
ota = {
    "version": "5.0.1",
    "notes": "STARK OMNI-CORE V5.0 stable — all 50 features wired",
    "skills": [
        {"trigger": "aaj ka hisab", "tool": "get_hisab_balance", "arg": ""},
        {"trigger": "ram saaf karo", "tool": "clean_ram", "arg": ""},
        {"trigger": "battery batao", "tool": "get_battery", "arg": ""},
        {"trigger": "mausam batao", "tool": "get_weather", "arg": "{\"city\":\"Delhi\"}"},
        {"trigger": "news sunao", "tool": "get_news", "arg": ""}
    ]
}
with open("ota_patch.json", "w", encoding="utf-8") as f:
    json.dump(ota, f, indent=2)
print("wrote ota_patch.json")

# 2. Patch ReflexBrain: VoiceLock + location/sms/calls offline quick + duplicate guard clean
rf = "app/src/main/java/com/smilespreader05/jarvis/ReflexBrain.kt"
s = open(rf, encoding="utf-8").read()

if "VoiceLockManager" not in s:
    s = s.replace(
        "val hardware = HardwareController(context.applicationContext)",
        "val hardware = HardwareController(context.applicationContext)\n    private val skills = DynamicSkillEngine(context.applicationContext)\n    private val voiceLock = VoiceLockManager(context.applicationContext)\n    private val adv = AdvancedHardwareHelper(context.applicationContext)\n    private val battery = BatteryAwareManager(context.applicationContext)"
    )

# Clean any duplicated AEGIS check block and wire skills + extra reflex
old_chunk = '''        val verdict = AegisGuard.inspectCommand(input)
        if (verdict.blocked) return ReflexResult(true, "AEGIS ALERT (${verdict.severity}): ${verdict.reason}")
        if (verdict.blocked) return ReflexResult(true, "AEGIS ALERT (${verdict.severity}): ${verdict.reason}")
        skills.matchSkill(input)?.let { (tool, arg) -> return ReflexResult(true, ToolExecutor(hardware).execute(tool, arg)) }'''

new_chunk = '''        val verdict = AegisGuard.inspectCommand(input)
        if (verdict.blocked) return ReflexResult(true, "AEGIS ALERT (${verdict.severity}): ${verdict.reason}")

        // Voice Lock commands
        val vlockOn = Regex("""^voice\\s*lock\\s*on\\s+(.+)$""", RegexOption.IGNORE_CASE).find(input)
        if (vlockOn != null) {
            return ReflexResult(true, voiceLock.enableWithPassphrase(vlockOn.groupValues[1]))
        }
        if (lower == "voice lock off" || lower == "disable voice lock") {
            return ReflexResult(true, voiceLock.disable())
        }

        // Dynamic Skills match
        skills.matchSkill(input)?.let { (tool, arg) ->
            return ReflexResult(true, ToolExecutor(hardware).execute(tool, arg))
        }

        if (lower == "list skills" || lower == "show skills") {
            return ReflexResult(true, skills.listSkills())
        }
        if (matchesAny(lower, "low power mode", "battery mode")) {
            return ReflexResult(true, "Battery ${battery.currentBatteryPct()}% | LowPower=${battery.isLowPowerMode()}")
        }'''

if old_chunk in s:
    s = s.replace(old_chunk, new_chunk)
elif "skills.matchSkill(input)" in s and "vlockOn" not in s:
    # remove duplicate aegis line if present
    s = s.replace(
        '        if (verdict.blocked) return ReflexResult(true, "AEGIS ALERT (${verdict.severity}): ${verdict.reason}")\n        if (verdict.blocked) return ReflexResult(true, "AEGIS ALERT (${verdict.severity}): ${verdict.reason}")',
        '        if (verdict.blocked) return ReflexResult(true, "AEGIS ALERT (${verdict.severity}): ${verdict.reason}")'
    )
    s = s.replace(
        '        skills.matchSkill(input)?.let { (tool, arg) -> return ReflexResult(true, ToolExecutor(hardware).execute(tool, arg)) }',
        new_chunk.split("AEGIS ALERT (${verdict.severity}): ${verdict.reason}\")\n\n")[1]
    )

open(rf, "w", encoding="utf-8").write(s)
print("patched ReflexBrain final")
