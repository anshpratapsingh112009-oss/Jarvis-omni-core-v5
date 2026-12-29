ma = "app/src/main/java/com/smilespreader05/jarvis/MainActivity.kt"
s = open(ma, encoding="utf-8").read()

if "camPermLauncher" not in s:
    # Add camera permission launcher after permLauncher
    marker = "    val overlayLauncher = rememberLauncherForActivityResult"
    cam_launcher = '''    val camPermLauncher = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        JarvisVoiceService.logState.value += if (granted)
            "\\n📷 Camera permission granted — ab CAM WAVE dabao"
        else
            "\\n❌ Camera permission denied"
    }

'''
    if marker in s:
        s = s.replace(marker, cam_launcher + marker)

    # Replace CAM WAVE permission message with direct request
    old_msg = 'JarvisVoiceService.logState.value += "\\\\nGrant Camera permission first via OCR button"'
    new_msg = 'camPermLauncher.launch(Manifest.permission.CAMERA)'
    if old_msg in s:
        s = s.replace(old_msg, new_msg)
    else:
        # try unescaped version if needed
        s = s.replace('JarvisVoiceService.logState.value += "\\nGrant Camera permission first via OCR button"',
                      'camPermLauncher.launch(Manifest.permission.CAMERA)')

    open(ma, "w", encoding="utf-8").write(s)
    print("patched MainActivity CAM WAVE permission")
else:
    print("MainActivity already has camPermLauncher")
