path = "app/src/main/java/com/smilespreader05/jarvis/MainActivity.kt"
with open(path, "r", encoding="utf-8") as f:
    s = f.read()

if "ACTION_ACCESSIBILITY_SETTINGS" not in s:
    marker = '    fun launchHud() {'
    acc_func = '''    fun openAccessibilitySettings() {
        val i = Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS)
        i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        context.startActivity(i)
    }

'''
    s = s.replace(marker, acc_func + marker)

    btn_marker = '''                Button(
                    onClick = { launchHud() },'''
    acc_btn = '''                OutlinedButton(
                    onClick = { openAccessibilitySettings() },
                    modifier = Modifier.weight(1f)
                ) { Text("♿ AUTO") }
'''
    s = s.replace(btn_marker, acc_btn + btn_marker)

    with open(path, "w", encoding="utf-8") as f:
        f.write(s)
    print("patched MainActivity.kt with Accessibility button")
else:
    print("MainActivity already has Accessibility button")
