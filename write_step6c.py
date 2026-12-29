content = '''package com.smilespreader05.jarvis

import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.os.Bundle
import android.webkit.WebView
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.viewinterop.AndroidView

class SandboxActivity : ComponentActivity() {
    companion object {
        val DEFAULT_HTML = """<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>body{background:#0A0E27;color:#00E5FF;font-family:sans-serif;padding:20px}button{background:#00E5FF;color:#0A0E27;border:0;padding:12px 20px;border-radius:8px;font-size:16px}</style></head><body><h2>JARVIS Sandbox</h2><p>Edit code and tap RUN</p><button onclick="document.getElementById('o').innerText='Hello from JS!'">Click Me</button><p id="o"></p></body></html>"""
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        val initial = intent.getStringExtra("html") ?: DEFAULT_HTML
        setContent { SandboxScreen(initial) }
    }
}

@Composable
fun SandboxScreen(initialHtml: String) {
    val context = LocalContext.current
    var code by remember { mutableStateOf(initialHtml) }
    var preview by remember { mutableStateOf(initialHtml) }
    var runId by remember { mutableStateOf(0) }

    MaterialTheme(colorScheme = darkColorScheme(
        background = Color(0xFF0A0E27), surface = Color(0xFF111631),
        primary = Color(0xFF00E5FF), onBackground = Color(0xFFE0F7FA), onSurface = Color(0xFFE0F7FA)
    )) {
        Column(
            Modifier.fillMaxSize().background(Color(0xFF0A0E27))
                .systemBarsPadding().padding(10.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            Row(verticalAlignment = androidx.compose.ui.Alignment.CenterVertically) {
                Text("LIVE SANDBOX", color = Color(0xFF00E5FF), fontSize = 18.sp, modifier = Modifier.weight(1f))
                OutlinedButton(onClick = {
                    val cm = context.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
                    cm.setPrimaryClip(ClipData.newPlainText("JARVIS Sandbox", code))
                    Toast.makeText(context, "Copied", Toast.LENGTH_SHORT).show()
                }) { Text("COPY") }
                Spacer(Modifier.width(6.dp))
                Button(onClick = { preview = code; runId++ }) { Text("RUN") }
            }
            OutlinedTextField(
                value = code,
                onValueChange = { code = it },
                modifier = Modifier.fillMaxWidth().weight(1f),
                textStyle = TextStyle(fontFamily = FontFamily.Monospace, fontSize = 12.sp, color = Color(0xFFB2EBF2))
            )
            AndroidView(
                factory = { ctx -> WebView(ctx).apply {
                    settings.javaScriptEnabled = true
                    settings.domStorageEnabled = true
                } },
                update = { wv ->
                    if (runId >= 0) {
                        wv.loadDataWithBaseURL(null, preview, "text/html", "utf-8", null)
                    }
                },
                modifier = Modifier.fillMaxWidth().weight(1f)
            )
        }
    }
}
'''
with open("app/src/main/java/com/smilespreader05/jarvis/SandboxActivity.kt", "w", encoding="utf-8") as f:
    f.write(content)
print("wrote SandboxActivity.kt")
