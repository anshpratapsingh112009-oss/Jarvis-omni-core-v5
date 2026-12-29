content = r'''package com.smilespreader05.jarvis

import android.Manifest
import android.app.Activity
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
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
import androidx.core.content.ContextCompat
import androidx.lifecycle.LifecycleOwner
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch

fun hasMicPermission(context: Context): Boolean =
    ContextCompat.checkSelfPermission(context, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED

fun hasCamPermission(context: Context): Boolean =
    ContextCompat.checkSelfPermission(context, Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent { JarvisRoot() }
    }
}

@Composable
fun JarvisRoot() {
    val context = LocalContext.current
    val lifecycleOwner = context as? LifecycleOwner
    val scope = rememberCoroutineScope()
    val log by JarvisVoiceService.logState.collectAsState()
    val mode by JarvisVoiceService.modeState.collectAsState()
    val muted by JarvisVoiceService.mutedState.collectAsState()

    var textCmd by remember { mutableStateOf("") }
    var hasMic by remember { mutableStateOf(hasMicPermission(context)) }
    var hasOverlay by remember { mutableStateOf(Settings.canDrawOverlays(context)) }
    var showVault by remember { mutableStateOf(false) }
    var camWaveOn by remember { mutableStateOf(false) }
    var camTrigger by remember { mutableStateOf<CameraHandWaveTrigger?>(null) }

    val permLauncher = rememberLauncherForActivityResult(ActivityResultContracts.RequestMultiplePermissions()) { result ->
        hasMic = result[Manifest.permission.RECORD_AUDIO] == true || hasMicPermission(context)
    }

    val camPermLauncher = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        JarvisVoiceService.logState.value += if (granted)
            "\n📷 Camera permission granted — ab CAM WAVE dabao"
        else
            "\n❌ Camera permission denied"
    }

    val overlayLauncher = rememberLauncherForActivityResult(ActivityResultContracts.StartActivityForResult()) {
        hasOverlay = Settings.canDrawOverlays(context)
        if (hasOverlay) {
            android.os.Handler(android.os.Looper.getMainLooper()).postDelayed({
                try {
                    ContextCompat.startForegroundService(context, Intent(context, JarvisHudService::class.java))
                    JarvisVoiceService.logState.value += "\nHUD Starting..."
                } catch (e: Exception) {
                    JarvisVoiceService.logState.value += "\nHUD start failed: ${e.message}"
                }
            }, 300)
        }
    }

    fun ensurePerms(): Boolean {
        if (hasMicPermission(context)) return true
        val perms = mutableListOf(Manifest.permission.RECORD_AUDIO)
        if (Build.VERSION.SDK_INT >= 33) perms.add(Manifest.permission.POST_NOTIFICATIONS)
        permLauncher.launch(perms.toTypedArray())
        return false
    }

    fun sendAction(action: String, extraText: String? = null) {
        if (!ensurePerms()) return
        val i = Intent(context, JarvisVoiceService::class.java).setAction(action)
        if (extraText != null) i.putExtra("text", extraText)
        try { ContextCompat.startForegroundService(context, i) } catch (e: Exception) {
            JarvisVoiceService.logState.value += "\nService start error: ${e.message}"
        }
    }

    fun openNotificationAccess() {
        try {
            val i = Intent(Settings.ACTION_NOTIFICATION_LISTENER_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            context.startActivity(i)
        } catch (e: Exception) {
            JarvisVoiceService.logState.value += "\nSettings error: ${e.message}"
        }
    }

    fun openAccessibilitySettings() {
        try {
            val i = Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            context.startActivity(i)
        } catch (e: Exception) {
            JarvisVoiceService.logState.value += "\nSettings error: ${e.message}"
        }
    }

    fun launchHud() {
        if (Settings.canDrawOverlays(context)) {
            try {
                ContextCompat.startForegroundService(context, Intent(context, JarvisHudService::class.java))
                JarvisVoiceService.logState.value += "\nHUD Starting..."
            } catch (e: Exception) {
                JarvisVoiceService.logState.value += "\nHUD start failed: ${e.message}"
            }
        } else {
            val i = Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:${context.packageName}"))
            overlayLauncher.launch(i)
        }
    }

    val fallbackLauncher = rememberLauncherForActivityResult(ActivityResultContracts.StartActivityForResult()) { res ->
        val text = res.data?.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)?.firstOrNull()
        if (!text.isNullOrBlank()) sendAction(JarvisVoiceService.ACTION_TEXT, text)
    }

    fun onMicPress() {
        if (!ensurePerms()) return
        if (SpeechRecognizer.isRecognitionAvailable(context)) {
            sendAction(JarvisVoiceService.ACTION_MIC)
        } else {
            val intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
                putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                putExtra(RecognizerIntent.EXTRA_LANGUAGE, "en-IN")
                putExtra(RecognizerIntent.EXTRA_PROMPT, "Speak to JARVIS")
            }
            try { fallbackLauncher.launch(intent) } catch (e: Exception) {
                JarvisVoiceService.logState.value += "\nSpeech unavailable: ${e.message}"
            }
        }
    }

    MaterialTheme(colorScheme = darkColorScheme(
        background = Color(0xFF0A0E27), surface = Color(0xFF111631),
        primary = Color(0xFF00E5FF), onBackground = Color(0xFFE0F7FA), onSurface = Color(0xFFE0F7FA)
    )) {
        Column(
            modifier = Modifier.fillMaxSize().background(Color(0xFF0A0E27))
                .systemBarsPadding().padding(12.dp).verticalScroll(rememberScrollState()),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text("STARK OMNI-CORE V5.0", color = Color(0xFF00E5FF), fontSize = 20.sp, modifier = Modifier.weight(1f))
                Text("● $mode", color = Color(0xFF80DEEA), fontSize = 13.sp)
            }
            Text(
                if (hasMic) "Mic permission OK" else "Mic permission needed for voice",
                color = Color(0xFF607D8B), fontSize = 11.sp
            )

            Button(
                onClick = { showVault = true },
                modifier = Modifier.fillMaxWidth(),
                colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF00838F))
            ) { Text("🔑 SET API KEYS (GROQ / GEMINI)") }

            // Row 1: Voice modes
            Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                Button(onClick = { onMicPress() }, modifier = Modifier.weight(1f)) { Text("🎤 MIC") }
                Button(
                    onClick = { sendAction(if (mode == "LIVE") JarvisVoiceService.ACTION_STOP else JarvisVoiceService.ACTION_LIVE) },
                    modifier = Modifier.weight(1f),
                    colors = ButtonDefaults.buttonColors(containerColor = if (mode == "LIVE") Color(0xFF00C853) else Color(0xFF1565C0))
                ) { Text(if (mode == "LIVE") "LIVE ●" else "LIVE") }
                Button(
                    onClick = { sendAction(if (mode == "WAKE") JarvisVoiceService.ACTION_STOP else JarvisVoiceService.ACTION_WAKE) },
                    modifier = Modifier.weight(1f),
                    colors = ButtonDefaults.buttonColors(containerColor = if (mode == "WAKE") Color(0xFFFFAB00) else Color(0xFF455A64))
                ) { Text(if (mode == "WAKE") "WAKE ●" else "WAKE") }
            }

            // Row 2: Controls & HUD
            Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                OutlinedButton(onClick = { sendAction(JarvisVoiceService.ACTION_MUTE) }, modifier = Modifier.weight(1f)) {
                    Text(if (muted) "🔇" else "🔊")
                }
                OutlinedButton(onClick = { openAccessibilitySettings() }, modifier = Modifier.weight(1f)) { Text("♿ AUTO") }
                Button(
                    onClick = { launchHud() },
                    colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF6A1B9A)),
                    modifier = Modifier.weight(1f)
                ) { Text("HUD") }
                OutlinedButton(onClick = { sendAction(JarvisVoiceService.ACTION_STOP) }, modifier = Modifier.weight(1f)) {
                    Text("⏹")
                }
                Button(
                    onClick = {
                        try {
                            if (camWaveOn) {
                                camTrigger?.stop(); camTrigger = null; camWaveOn = false
                                JarvisVoiceService.logState.value += "\n📷 Camera Wave OFF"
                            }
                        } catch (_: Exception) {}
                        context.stopService(Intent(context, JarvisVoiceService::class.java))
                        context.stopService(Intent(context, JarvisHudService::class.java))
                        JarvisVoiceService.resetStates()
                        JarvisVoiceService.logState.value = "System shut down."
                        (context as? Activity)?.finishAffinity()
                    },
                    colors = ButtonDefaults.buttonColors(containerColor = Color(0xFFFF1744)),
                    modifier = Modifier.weight(1f)
                ) { Text("🛑") }
            }

            // Row 3: Sandbox, OCR, Termux, Aegis
            Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                Button(onClick = {
                    context.startActivity(Intent(context, SandboxActivity::class.java))
                }, modifier = Modifier.weight(1f)) { Text("SANDBOX") }
                Button(onClick = {
                    context.startActivity(Intent(context, OcrActivity::class.java))
                }, modifier = Modifier.weight(1f)) { Text("OCR") }
                OutlinedButton(onClick = {
                    val res = TermuxBridge.runCommand(context, "echo JARVIS_TERMUX_OK")
                    JarvisVoiceService.logState.value += "\n$res"
                }, modifier = Modifier.weight(1f)) { Text("TERMUX") }
                OutlinedButton(onClick = { openNotificationAccess() }, modifier = Modifier.weight(1f)) { Text("🔔 AEGIS") }
            }

            // Row 4: SOS, Weather, News
            Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                Button(onClick = {
                    val phone = VaultManager(context).getTrustedSosPhone()
                    val msg = SosManager(context).triggerSos(phone, "JARVIS SOS: Emergency assistance needed.")
                    JarvisVoiceService.logState.value += "\n$msg"
                }, colors = ButtonDefaults.buttonColors(containerColor = Color(0xFFFF1744)), modifier = Modifier.weight(1f)) { Text("SOS") }
                OutlinedButton(onClick = {
                    scope.launch(Dispatchers.IO) {
                        val w = WebBriefing().getWeather("Delhi")
                        JarvisVoiceService.logState.value += "\n$w"
                    }
                }, modifier = Modifier.weight(1f)) { Text("WTHR") }
                OutlinedButton(onClick = {
                    scope.launch(Dispatchers.IO) {
                        val n = WebBriefing().getNewsHeadlines()
                        JarvisVoiceService.logState.value += "\n$n"
                    }
                }, modifier = Modifier.weight(1f)) { Text("NEWS") }
            }

            // Row 5: CAM WAVE, OTA SYNC
            Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                OutlinedButton(onClick = {
                    if (camWaveOn) {
                        camTrigger?.stop()
                        camTrigger = null
                        camWaveOn = false
                        JarvisVoiceService.logState.value += "\n📷 Camera Wave OFF"
                    } else {
                        if (!hasCamPermission(context)) {
                            camPermLauncher.launch(Manifest.permission.CAMERA)
                        } else if (lifecycleOwner != null) {
                            val t = CameraHandWaveTrigger(context) {
                                sendAction(JarvisVoiceService.ACTION_MIC)
                                JarvisVoiceService.logState.value += "\n👋 Camera Wave detected — listening"
                            }
                            if (t.start(lifecycleOwner)) {
                                camTrigger = t
                                camWaveOn = true
                                JarvisVoiceService.logState.value += "\n📷 Camera Wave ON (front cam)"
                            }
                        }
                    }
                }, modifier = Modifier.weight(1f)) { Text(if (camWaveOn) "CAM ON ●" else "CAM WAVE") }
                OutlinedButton(onClick = {
                    scope.launch(Dispatchers.IO) {
                        val res = OtaSkillEngine(context).syncPatch()
                        JarvisVoiceService.logState.value += "\n$res"
                    }
                }, modifier = Modifier.weight(1f)) { Text("OTA SYNC") }
            }

            // Text Console
            Card(shape = RoundedCornerShape(12.dp), colors = CardDefaults.cardColors(containerColor = Color(0xFF111631))) {
                Column(Modifier.padding(10.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("Text Console", color = Color(0xFF00E5FF), fontSize = 13.sp)
                    Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                        OutlinedTextField(
                            value = textCmd,
                            onValueChange = { textCmd = it },
                            label = { Text("batti jalao / lung hologram / mix HCl+NaOH...") },
                            modifier = Modifier.weight(1f),
                            singleLine = true
                        )
                        Button(onClick = {
                            if (textCmd.isNotBlank()) {
                                sendAction(JarvisVoiceService.ACTION_TEXT, textCmd)
                                textCmd = ""
                            }
                        }) { Text("SEND") }
                    }
                }
            }

            // Row 6: Backup
            Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                OutlinedButton(onClick = {
                    val msg = BackupExporter(context).exportLedgerCsv(ChronicleDb(context))
                    JarvisVoiceService.logState.value += "\n$msg"
                }, modifier = Modifier.weight(1f)) { Text("CSV BACKUP") }
                OutlinedButton(onClick = {
                    val msg = BackupExporter(context).exportFullJson(ChronicleDb(context))
                    JarvisVoiceService.logState.value += "\n$msg"
                }, modifier = Modifier.weight(1f)) { Text("JSON BACKUP") }
            }

            if (showVault) {
                VaultDialog(
                    onDismiss = { showVault = false },
                    onSaved = { msg -> JarvisVoiceService.logState.value += "\n$msg" }
                )
            }

            // Live Log
            Card(shape = RoundedCornerShape(12.dp), colors = CardDefaults.cardColors(containerColor = Color(0xFF111631))) {
                Column(Modifier.padding(10.dp)) {
                    Text("Live Log", color = Color(0xFF00E5FF), fontSize = 13.sp)
                    Spacer(Modifier.height(6.dp))
                    Text(log, color = Color(0xFFB2EBF2), fontSize = 12.sp)
                }
            }
        }
    }
}
'''
open("app/src/main/java/com/smilespreader05/jarvis/MainActivity.kt", "w", encoding="utf-8").write(content)
print("wrote clean balanced MainActivity.kt")
