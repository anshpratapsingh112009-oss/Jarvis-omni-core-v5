mp = "app/src/main/java/com/smilespreader05/jarvis/MainActivity.kt"
s = open(mp, encoding="utf-8").read()

if "SOS" not in s:
    if "rememberCoroutineScope" not in s:
        s = s.replace("import androidx.compose.runtime.*", "import androidx.compose.runtime.*\nimport androidx.compose.runtime.rememberCoroutineScope\nimport kotlinx.coroutines.Dispatchers\nimport kotlinx.coroutines.launch")
    if "val scope = rememberCoroutineScope()" not in s:
        s = s.replace("val context = LocalContext.current", "val context = LocalContext.current\n    val scope = rememberCoroutineScope()")
    row = '''            Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                Button(onClick = {
                    val phone = VaultManager(context).getTrustedSosPhone()
                    val msg = SosManager(context).triggerSos(phone, "JARVIS SOS: Emergency assistance needed.")
                    JarvisVoiceService.logState.value += "\\n$msg"
                }, colors = ButtonDefaults.buttonColors(containerColor = Color(0xFFFF1744)), modifier = Modifier.weight(1f)) { Text("SOS") }
                OutlinedButton(onClick = {
                    scope.launch(Dispatchers.IO) {
                        val w = WebBriefing().getWeather("Delhi")
                        JarvisVoiceService.logState.value += "\\n$w"
                    }
                }, modifier = Modifier.weight(1f)) { Text("WTHR") }
                OutlinedButton(onClick = {
                    scope.launch(Dispatchers.IO) {
                        val n = WebBriefing().getNewsHeadlines()
                        JarvisVoiceService.logState.value += "\\n$n"
                    }
                }, modifier = Modifier.weight(1f)) { Text("NEWS") }
            }

'''
    marker = '''            Card(shape = RoundedCornerShape(12.dp), colors = CardDefaults.cardColors(containerColor = Color(0xFF111631))) {
                Column(Modifier.padding(10.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("Text Console"'''
    if marker in s:
        s = s.replace(marker, row + marker)
        open(mp, "w", encoding="utf-8").write(s)
        print("patched MainActivity with SOS/WTHR/NEWS")
    else:
        print("WARN: MainActivity Text Console marker not found")
else:
    print("MainActivity already has SOS row")
