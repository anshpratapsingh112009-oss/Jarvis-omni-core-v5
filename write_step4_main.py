path = "app/src/main/java/com/smilespreader05/jarvis/MainActivity.kt"
with open(path, "r", encoding="utf-8") as f:
    s = f.read()

s = s.replace(
    "import android.os.Bundle\n",
    "import android.net.Uri\nimport android.os.Bundle\nimport android.provider.Settings\n"
)

marker = '    val fallbackLauncher = rememberLauncherForActivityResult'
insert_code = '''    var hasOverlay by remember { mutableStateOf(Settings.canDrawOverlays(context)) }
    val overlayLauncher = rememberLauncherForActivityResult(ActivityResultContracts.StartActivityForResult()) {
        hasOverlay = Settings.canDrawOverlays(context)
        if (hasOverlay) {
            ContextCompat.startForegroundService(context, Intent(context, JarvisHudService::class.java))
        }
    }
    fun launchHud() {
        if (Settings.canDrawOverlays(context)) {
            ContextCompat.startForegroundService(context, Intent(context, JarvisHudService::class.java))
        } else {
            val i = Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:${context.packageName}"))
            overlayLauncher.launch(i)
        }
    }

'''
if "launchHud()" not in s:
    s = s.replace(marker, insert_code + marker)

btn_marker = '''                Button(
                    onClick = {
                        context.stopService'''
hud_btn = '''                Button(
                    onClick = { launchHud() },
                    colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF6A1B9A)),
                    modifier = Modifier.weight(1f)
                ) { Text("HUD") }
'''
if 'Text("HUD")' not in s:
    s = s.replace('                OutlinedButton(onClick = { sendAction(JarvisVoiceService.ACTION_STOP) }, modifier = Modifier.weight(1f)) {',
                  hud_btn + '                OutlinedButton(onClick = { sendAction(JarvisVoiceService.ACTION_STOP) }, modifier = Modifier.weight(1f)) {')

with open(path, "w", encoding="utf-8") as f:
    f.write(s)
print("patched MainActivity with HUD launch")
