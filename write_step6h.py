path = "app/src/main/java/com/smilespreader05/jarvis/MainActivity.kt"
with open(path, "r", encoding="utf-8") as f:
    s = f.read()

if "openNotificationAccess" not in s:
    s = s.replace(
        "    fun launchHud() {",
'''    fun openNotificationAccess() {
        val i = Intent(Settings.ACTION_NOTIFICATION_LISTENER_SETTINGS)
        i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        context.startActivity(i)
    }

    fun launchHud() {'''
    )

row = '''            Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                Button(onClick = {
                    context.startActivity(Intent(context, SandboxActivity::class.java))
                }, modifier = Modifier.weight(1f)) { Text("SANDBOX") }
                Button(onClick = {
                    context.startActivity(Intent(context, OcrActivity::class.java))
                }, modifier = Modifier.weight(1f)) { Text("OCR") }
                OutlinedButton(onClick = { openNotificationAccess() }, modifier = Modifier.weight(1f)) { Text("🔔 AEGIS") }
            }

'''
marker = '''            Card(shape = RoundedCornerShape(12.dp), colors = CardDefaults.cardColors(containerColor = Color(0xFF111631))) {
                Column(Modifier.padding(10.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("Text Console", color = Color(0xFF00E5FF), fontSize = 13.sp)'''
if "SANDBOX" not in s:
    if marker in s:
        s = s.replace(marker, row + marker)
    else:
        print("WARN: Text Console marker not found, adding buttons before Live Log Card")
        s = s.replace('            Card(shape = RoundedCornerShape(12.dp), colors = CardDefaults.cardColors(containerColor = Color(0xFF111631))) {\n                Column(Modifier.padding(10.dp)) {\n                    Text("Live Log"', row + '            Card(shape = RoundedCornerShape(12.dp), colors = CardDefaults.cardColors(containerColor = Color(0xFF111631))) {\n                Column(Modifier.padding(10.dp)) {\n                    Text("Live Log"')
    with open(path, "w", encoding="utf-8") as f:
        f.write(s)
    print("patched MainActivity with SANDBOX/OCR/AEGIS")
else:
    print("MainActivity already has SANDBOX/OCR/AEGIS")
