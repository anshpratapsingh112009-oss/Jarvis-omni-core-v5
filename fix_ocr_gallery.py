content = r'''package com.smilespreader05.jarvis

import android.Manifest
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Bundle
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.result.contract.ActivityResultContracts
import androidx.camera.core.CameraSelector
import androidx.camera.core.ImageAnalysis
import androidx.camera.core.Preview
import androidx.camera.lifecycle.ProcessCameraProvider
import androidx.camera.view.PreviewView
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.core.content.ContextCompat
import com.google.mlkit.vision.common.InputImage
import com.google.mlkit.vision.text.TextRecognition
import com.google.mlkit.vision.text.latin.TextRecognizerOptions
import java.util.concurrent.Executors

class OcrActivity : ComponentActivity() {
    private val executor = Executors.newSingleThreadExecutor()
    private val recognizer = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS)

    override fun onDestroy() {
        try { executor.shutdown(); recognizer.close() } catch (_: Exception) {}
        super.onDestroy()
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent { OcrScreen() }
    }

    fun recognizeFromUri(uri: Uri, onText: (String) -> Unit) {
        try {
            val img = InputImage.fromFilePath(this, uri)
            recognizer.process(img)
                .addOnSuccessListener { r -> onText(r.text) }
                .addOnFailureListener { e ->
                    Toast.makeText(this, "OCR fail: ${e.message}", Toast.LENGTH_SHORT).show()
                }
        } catch (e: Exception) {
            Toast.makeText(this, "Image read error: ${e.message}", Toast.LENGTH_SHORT).show()
        }
    }

    @OptIn(androidx.camera.core.ExperimentalGetImage::class)
    fun startCamera(pv: PreviewView, onText: (String) -> Unit) {
        val future = ProcessCameraProvider.getInstance(this)
        future.addListener({
            try {
                val provider = future.get()
                val preview = Preview.Builder().build().also { it.setSurfaceProvider(pv.surfaceProvider) }
                val analysis = ImageAnalysis.Builder()
                    .setBackpressureStrategy(ImageAnalysis.STRATEGY_KEEP_ONLY_LATEST)
                    .build()
                analysis.setAnalyzer(executor) { imageProxy ->
                    val media = imageProxy.image
                    if (media != null) {
                        val input = InputImage.fromMediaImage(media, imageProxy.imageInfo.rotationDegrees)
                        recognizer.process(input)
                            .addOnSuccessListener { r -> if (r.text.isNotBlank()) onText(r.text) }
                            .addOnCompleteListener { imageProxy.close() }
                    } else imageProxy.close()
                }
                provider.unbindAll()
                provider.bindToLifecycle(this, CameraSelector.DEFAULT_BACK_CAMERA, preview, analysis)
            } catch (_: Exception) {}
        }, ContextCompat.getMainExecutor(this))
    }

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
        var autoAsk by remember { mutableStateOf(true) }
        var camMode by remember { mutableStateOf(true) }

        val camPermLauncher = rememberLauncherForActivityResult(
            ActivityResultContracts.RequestPermission()
        ) { granted -> hasCam = granted }

        fun askJarvis(t: String) {
            if (t.isBlank()) {
                Toast.makeText(context, "No text to send", Toast.LENGTH_SHORT).show()
                return
            }
            val i = Intent(context, JarvisVoiceService::class.java)
                .setAction(JarvisVoiceService.ACTION_TEXT)
                .putExtra("text", t)
            try {
                ContextCompat.startForegroundService(context, i)
                JarvisVoiceService.logState.value += "\n📷 OCR → JARVIS: ${t.take(80)}"
                Toast.makeText(context, "Sent to JARVIS", Toast.LENGTH_SHORT).show()
            } catch (e: Exception) {
                Toast.makeText(context, "JARVIS error: ${e.message}", Toast.LENGTH_SHORT).show()
            }
        }

        val galleryLauncher = rememberLauncherForActivityResult(
            ActivityResultContracts.GetContent()
        ) { uri ->
            if (uri != null) {
                val act = context as? OcrActivity
                if (act != null) {
                    Toast.makeText(context, "Reading gallery image...", Toast.LENGTH_SHORT).show()
                    act.recognizeFromUri(uri) { t ->
                        text = t
                        if (t.isBlank()) {
                            Toast.makeText(context, "Koi text nahi mila image me", Toast.LENGTH_SHORT).show()
                        } else if (autoAsk) {
                            askJarvis(t)
                        }
                    }
                }
            }
        }

        MaterialTheme(colorScheme = darkColorScheme(
            background = Color(0xFF0A0E27), primary = Color(0xFF00E5FF)
        )) {
            Column(
                Modifier.fillMaxSize().background(Color(0xFF0A0E27))
                    .systemBarsPadding().padding(10.dp).verticalScroll(rememberScrollState()),
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("JARVIS OCR + Gallery", color = Color(0xFF00E5FF), fontSize = 18.sp, modifier = Modifier.weight(1f))
                    OutlinedButton(onClick = { (context as? ComponentActivity)?.finish() }) { Text("←") }
                }

                Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    Button(
                        onClick = { camMode = true },
                        modifier = Modifier.weight(1f),
                        colors = ButtonDefaults.buttonColors(
                            containerColor = if (camMode) Color(0xFF00838F) else Color(0xFF263238)
                        )
                    ) { Text("📷 CAMERA") }
                    Button(
                        onClick = {
                            camMode = false
                            galleryLauncher.launch("image/*")
                        },
                        modifier = Modifier.weight(1f),
                        colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF6A1B9A))
                    ) { Text("🖼️ GALLERY") }
                }

                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(
                        "Auto ask JARVIS after gallery OCR",
                        color = Color(0xFF80DEEA),
                        fontSize = 12.sp,
                        modifier = Modifier.weight(1f)
                    )
                    Switch(checked = autoAsk, onCheckedChange = { autoAsk = it })
                }

                if (camMode) {
                    if (!hasCam) {
                        Button(
                            onClick = { camPermLauncher.launch(Manifest.permission.CAMERA) },
                            modifier = Modifier.fillMaxWidth()
                        ) { Text("ENABLE CAMERA") }
                    } else {
                        AndroidView(
                            factory = { ctx ->
                                PreviewView(ctx).also { pv ->
                                    startCamera(pv) { newText -> text = newText }
                                }
                            },
                            modifier = Modifier
                                .fillMaxWidth()
                                .height(300.dp)
                                .border(1.dp, Color(0xFF00E5FF55), RoundedCornerShape(10.dp))
                        )
                    }
                } else {
                    Card(
                        colors = CardDefaults.cardColors(containerColor = Color(0xFF111631)),
                        modifier = Modifier.fillMaxWidth().height(300.dp)
                    ) {
                        Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                            Text(
                                "Tap 🖼️ GALLERY to pick an image",
                                color = Color(0xFF80DEEA), fontSize = 13.sp
                            )
                        }
                    }
                }

                Card(colors = CardDefaults.cardColors(containerColor = Color(0xFF111631))) {
                    Column(
                        Modifier.padding(10.dp),
                        verticalArrangement = Arrangement.spacedBy(6.dp)
                    ) {
                        Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            Button(
                                onClick = { askJarvis(text) },
                                modifier = Modifier.weight(1f)
                            ) { Text("🤖 ASK JARVIS") }
                            OutlinedButton(
                                onClick = {
                                    val cm = context.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
                                    cm.setPrimaryClip(ClipData.newPlainText("JARVIS OCR", text))
                                    Toast.makeText(context, "Copied", Toast.LENGTH_SHORT).show()
                                },
                                modifier = Modifier.weight(1f)
                            ) { Text("COPY") }
                            OutlinedButton(
                                onClick = { text = "" },
                                modifier = Modifier.weight(1f)
                            ) { Text("CLEAR") }
                        }
                        Text(
                            if (text.isBlank()) "Camera ya gallery se text scan karo..." else text,
                            color = Color(0xFFB2EBF2), fontSize = 13.sp
                        )
                    }
                }
            }
        }
    }
}
'''
open("app/src/main/java/com/smilespreader05/jarvis/OcrActivity.kt", "w", encoding="utf-8").write(content)
print("wrote new OcrActivity.kt with Gallery picker + Auto-Ask JARVIS")
