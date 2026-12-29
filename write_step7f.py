# 1. ReflexBrain offline balance check
rf_path = "app/src/main/java/com/smilespreader05/jarvis/ReflexBrain.kt"
with open(rf_path, "r", encoding="utf-8") as f:
    rf = f.read()

if "ChronicleDb" not in rf:
    rf = rf.replace(
        '        if (matchesAny(lower, "clear ram", "clean ram", "ram clean", "free memory"))\n            return ReflexResult(true, hardware.cleanRam())',
        '''        if (matchesAny(lower, "clear ram", "clean ram", "ram clean", "free memory"))
            return ReflexResult(true, hardware.cleanRam())
        if (lower == "balance" || lower == "hisab" || lower.contains("hisab balance") || lower.contains("kitna paisa") || lower.contains("total balance")) {
            return ReflexResult(true, ChronicleDb(hardware.appContext).getBalanceSummary())
        }'''
    )
    with open(rf_path, "w", encoding="utf-8") as f:
        f.write(rf)
    print("patched ReflexBrain offline balance")

# 2. MainActivity quick buttons for Backup CSV/JSON
ma_path = "app/src/main/java/com/smilespreader05/jarvis/MainActivity.kt"
with open(ma_path, "r", encoding="utf-8") as f:
    ma = f.read()

if "CSV BACKUP" not in ma:
    row = '''            Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                OutlinedButton(onClick = {
                    val msg = BackupExporter(context).exportLedgerCsv(ChronicleDb(context))
                    JarvisVoiceService.logState.value += "\\n$msg"
                }, modifier = Modifier.weight(1f)) { Text("CSV BACKUP") }
                OutlinedButton(onClick = {
                    val msg = BackupExporter(context).exportFullJson(ChronicleDb(context))
                    JarvisVoiceService.logState.value += "\\n$msg"
                }, modifier = Modifier.weight(1f)) { Text("JSON BACKUP") }
            }

'''
    marker = '''            Card(shape = RoundedCornerShape(12.dp), colors = CardDefaults.cardColors(containerColor = Color(0xFF111631))) {
                Column(Modifier.padding(10.dp)) {
                    Text("Live Log"'''
    if marker in ma:
        ma = ma.replace(marker, row + marker)
    else:
        # fallback before closing Column
        idx = ma.rfind("        }\n    }\n}")
        if idx != -1:
            ma = ma[:idx] + row + ma[idx:]
    with open(ma_path, "w", encoding="utf-8") as f:
        f.write(ma)
    print("patched MainActivity with Backup buttons")
else:
    print("MainActivity already has Backup buttons")
