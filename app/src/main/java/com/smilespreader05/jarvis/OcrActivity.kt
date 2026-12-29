package com.smilespreader05.jarvis

import android.Manifest
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.pm.PackageManager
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
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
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
