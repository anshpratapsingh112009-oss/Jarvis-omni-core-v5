tail = '''
    @Composable
    private fun OcrScreen() {
        val context = LocalContext.current
        var hasCam by remember {
            mutableStateOf(
                ContextCompat.checkSelfPermission(context, Manifest.permission.CAMERA) ==
                        PackageManager.PERMISSION_GRANTED
            )
        }
        var text by remember { mutableStateOf("") }
        val launcher = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
            hasCam = granted
        }

        MaterialTheme(colorScheme = darkColorScheme(
            background = Color(0xFF0A0E27), primary = Color(0xFF00E5FF)
        )) {
            Column(
                Modifier.fillMaxSize().background(Color(0xFF0A0E27))
                    .systemBarsPadding().padding(12.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp)
            ) {
                Text("JARVIS OCR Scanner", color = Color(0xFF00E5FF), fontSize = 20.sp)
                if (!hasCam) {
                    Button(
                        onClick = { launcher.launch(Manifest.permission.CAMERA) },
                        modifier = Modifier.fillMaxWidth()
                    ) { Text("ENABLE CAMERA") }
                } else {
                    AndroidView(
                        factory = { ctx ->
                            PreviewView(ctx).also { pv ->
                                startCamera(pv) { newText -> text = newText }
                            }
                        },
                        modifier = Modifier.fillMaxWidth().height(360.dp)
                    )
                }
                Card(colors = CardDefaults.cardColors(containerColor = Color(0xFF111631))) {
                    Column(Modifier.padding(10.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                        Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            Button(onClick = {
                                val cm = context.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
                                cm.setPrimaryClip(ClipData.newPlainText("JARVIS OCR", text))
                                Toast.makeText(context, "Copied", Toast.LENGTH_SHORT).show()
                            }, modifier = Modifier.weight(1f)) { Text("COPY") }
                            OutlinedButton(onClick = { text = "" }, modifier = Modifier.weight(1f)) { Text("CLEAR") }
                        }
                        Text(
                            if (text.isBlank()) "Point camera at text..." else text,
                            color = Color(0xFFB2EBF2),
                            fontSize = 13.sp
                        )
                    }
                }
            }
        }
    }
}
'''
with open("app/src/main/java/com/smilespreader05/jarvis/OcrActivity.kt", "a", encoding="utf-8") as f:
    f.write(tail)
print("appended OcrActivity.kt part 2")
