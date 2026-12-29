package com.smilespreader05.jarvis

import android.os.Bundle
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.lifecycleScope
import kotlinx.coroutines.launch

class MainActivity : ComponentActivity() {
    private lateinit var vault: VaultManager
    private lateinit var reflex: ReflexBrain
    private lateinit var neural: NeuralBrain

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        vault = VaultManager(this)
        reflex = ReflexBrain(this)
        neural = NeuralBrain(vault, reflex.hardware)

        setContent {
            var groq by remember { mutableStateOf(vault.getGroqKey()) }
            var gemini by remember { mutableStateOf(vault.getGeminiKey()) }
            var cmd by remember { mutableStateOf("") }
            var log by remember { mutableStateOf("JARVIS V5.0 Online. Try: torch on / battery / open whatsapp") }
            var busy by remember { mutableStateOf(false) }

            fun run(c: String) {
                if (c.isBlank() || busy) return
                log = "> $c\nThinking..."
                val r = reflex.process(c)
                if (r.handled) { log = "> $c\n[REFLEX] ${r.reply}"; return }
                busy = true
                lifecycleScope.launch {
                    val res = neural.ask(c)
                    busy = false
                    log = when (res) {
                        is NeuralBrain.AiResult.Success -> "> $c\n[${res.model}] ${res.text}"
                        is NeuralBrain.AiResult.Error -> "> $c\n[ERROR] ${res.message}"
                    }
                }
            }

            MaterialTheme(colorScheme = darkColorScheme(
                background = Color(0xFF0A0E27), surface = Color(0xFF111631),
                primary = Color(0xFF00E5FF), onBackground = Color(0xFFE0F7FA), onSurface = Color(0xFFE0F7FA)
            )) {
                Column(
                    Modifier.fillMaxSize().background(Color(0xFF0A0E27))
                        .systemBarsPadding().padding(16.dp).verticalScroll(rememberScrollState()),
                    verticalArrangement = Arrangement.spacedBy(12.dp)
                ) {
                    Text("STARK OMNI-CORE V5.0", color = Color(0xFF00E5FF), fontSize = 22.sp)
                    Text("Tool Calling + Reflex Active", color = Color(0xFF80DEEA), fontSize = 12.sp)

                    Card(shape = RoundedCornerShape(12.dp), colors = CardDefaults.cardColors(containerColor = Color(0xFF111631))) {
                        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                            Text("Encrypted API Vault", color = Color(0xFF00E5FF))
                            OutlinedTextField(groq, { groq = it }, label = { Text("Groq API Key") },
                                visualTransformation = PasswordVisualTransformation(), modifier = Modifier.fillMaxWidth(), singleLine = true)
                            OutlinedTextField(gemini, { gemini = it }, label = { Text("Gemini API Key") },
                                visualTransformation = PasswordVisualTransformation(), modifier = Modifier.fillMaxWidth(), singleLine = true)
                            Button(onClick = {
                                vault.saveApiKeys(groq, gemini)
                                Toast.makeText(this@MainActivity, "Vault Saved", Toast.LENGTH_SHORT).show()
                                log = "Keys saved securely."
                            }, modifier = Modifier.fillMaxWidth()) { Text("SAVE KEYS") }
                        }
                    }

                    Card(shape = RoundedCornerShape(12.dp), colors = CardDefaults.cardColors(containerColor = Color(0xFF111631))) {
                        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                            Text("Console (Reflex + AI Tool Calling)", color = Color(0xFF00E5FF))
                            OutlinedTextField(cmd, { cmd = it }, label = { Text("batti jalao / battery / open whatsapp...") }, modifier = Modifier.fillMaxWidth())
                            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                Button(onClick = { run(cmd) }, modifier = Modifier.weight(1f)) { Text(if (busy) "..." else "RUN") }
                                OutlinedButton(onClick = { run("torch on") }) { Text("Torch ON") }
                                OutlinedButton(onClick = { run("battery") }) { Text("Battery") }
                            }
                            Text(log, color = Color(0xFFB2EBF2), fontSize = 13.sp)
                        }
                    }
                }
            }
        }
    }
}
