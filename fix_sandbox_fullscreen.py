content = r'''package com.smilespreader05.jarvis

import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.graphics.Color as AndroidColor
import android.os.Bundle
import android.webkit.WebView
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.WindowInsetsControllerCompat

class SandboxActivity : ComponentActivity() {
    companion object {
        val DEFAULT_HTML = """<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>html,body{margin:0;height:100%;background:#04071a;color:#00E5FF;font-family:sans-serif;display:flex;flex-direction:column;align-items:center;justify-content:center}button{background:#00E5FF;color:#0A0E27;border:0;padding:12px 20px;border-radius:8px;font-size:16px}</style></head><body><h2>JARVIS Simulator</h2><button onclick="document.getElementById('o').innerText='Online!'">Run</button><p id="o"></p></body></html>"""
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        WindowCompat.setDecorFitsSystemWindows(window, false)
        val controller = WindowInsetsControllerCompat(window, window.decorView)
        controller.hide(WindowInsetsCompat.Type.systemBars())
        controller.systemBarsBehavior = WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
        val initial = intent.getStringExtra("html") ?: DEFAULT_HTML
        val startFull = intent.getBooleanExtra("fullscreen", true)
        setContent { SandboxScreen(initial, startFull) }
    }
}

@Composable
fun SandboxScreen(initialHtml: String, startFullscreen: Boolean) {
    val context = LocalContext.current
    var code by remember { mutableStateOf(initialHtml) }
    var preview by remember { mutableStateOf(initialHtml) }
    var runId by remember { mutableStateOf(0) }
    var showCode by remember { mutableStateOf(!startFullscreen) }

    Box(Modifier.fillMaxSize().background(Color(0xFF04071A))) {
        key(runId) {
            AndroidView(
                factory = { ctx ->
                    WebView(ctx).apply {
                        settings.javaScriptEnabled = true
                        settings.domStorageEnabled = true
                        settings.databaseEnabled = true
                        settings.useWideViewPort = false
                        settings.loadWithOverviewMode = false
                        settings.setSupportZoom(true)
                        settings.builtInZoomControls = false
                        setBackgroundColor(AndroidColor.parseColor("#04071A"))
                    }
                },
                update = { wv ->
                    wv.loadDataWithBaseURL("https://jarvis.local/", preview, "text/html", "utf-8", null)
                },
                modifier = Modifier.fillMaxSize()
            )
        }

        if (!startFullscreen) {
            Row(
                modifier = Modifier
                    .align(Alignment.TopEnd)
                    .padding(10.dp)
                    .background(Color(0xCC0A0E27), RoundedCornerShape(12.dp))
                    .padding(6.dp),
                horizontalArrangement = Arrangement.spacedBy(6.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                OutlinedButton(onClick = { (context as? ComponentActivity)?.finish() }) { Text("←") }
                OutlinedButton(onClick = { showCode = !showCode }) { Text("</>") }
                Button(onClick = { preview = code; runId++ }) { Text("↻") }
            }
        } else if (!showCode) {
            SmallFloatingActionButton(
                onClick = { showCode = true },
                modifier = Modifier
                    .align(Alignment.TopEnd)
                    .padding(top = 52.dp, end = 8.dp),
                containerColor = Color(0xAA111631),
                contentColor = Color(0xFF00E5FF)
            ) { Text("</>", fontSize = 11.sp) }
        }

        if (showCode) {
            Column(
                modifier = Modifier
                    .align(Alignment.BottomCenter)
                    .fillMaxWidth()
                    .heightIn(max = 360.dp)
                    .background(Color(0xF2111631), RoundedCornerShape(topStart = 16.dp, topEnd = 16.dp))
                    .border(1.dp, Color(0x5500E5FF), RoundedCornerShape(topStart = 16.dp, topEnd = 16.dp))
                    .padding(10.dp)
            ) {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    Text("HTML / JS Code", color = Color(0xFF00E5FF), fontSize = 13.sp, modifier = Modifier.weight(1f))
                    OutlinedButton(onClick = {
                        val cm = context.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
                        cm.setPrimaryClip(ClipData.newPlainText("JARVIS", code))
                        Toast.makeText(context, "Copied", Toast.LENGTH_SHORT).show()
                    }) { Text("COPY") }
                    Button(onClick = { preview = code; runId++ }) { Text("RUN") }
                    OutlinedButton(onClick = {
                        if (startFullscreen) showCode = false
                        else (context as? ComponentActivity)?.finish()
                    }) { Text("CLOSE") }
                }
                OutlinedTextField(
                    value = code,
                    onValueChange = { code = it },
                    modifier = Modifier.fillMaxWidth().weight(1f),
                    textStyle = TextStyle(fontFamily = FontFamily.Monospace, fontSize = 11.sp, color = Color(0xFFB2EBF2))
                )
            }
        }
    }
}
'''
open("app/src/main/java/com/smilespreader05/jarvis/SandboxActivity.kt", "w", encoding="utf-8").write(content)
print("wrote fixed SandboxActivity.kt")
