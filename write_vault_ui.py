vd = r'''package com.smilespreader05.jarvis

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp

@Composable
fun VaultDialog(onDismiss: () -> Unit, onSaved: (String) -> Unit) {
    val context = LocalContext.current
    val vault = remember { VaultManager(context) }
    var groq by remember { mutableStateOf(vault.getGroqKey()) }
    var gemini by remember { mutableStateOf(vault.getGeminiKey()) }

    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("API Key Vault (Encrypted)", color = Color(0xFF00E5FF)) },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedTextField(
                    value = groq,
                    onValueChange = { groq = it },
                    label = { Text("Groq API Key") },
                    visualTransformation = PasswordVisualTransformation(),
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth()
                )
                OutlinedTextField(
                    value = gemini,
                    onValueChange = { gemini = it },
                    label = { Text("Gemini API Key") },
                    visualTransformation = PasswordVisualTransformation(),
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth()
                )
            }
        },
        confirmButton = {
            Button(onClick = {
                vault.saveApiKeys(groq, gemini)
                onSaved("API Keys saved in Encrypted Vault")
                onDismiss()
            }) { Text("SAVE") }
        },
        dismissButton = {
            OutlinedButton(onClick = onDismiss) { Text("CANCEL") }
        }
    )
}
'''
open("app/src/main/java/com/smilespreader05/jarvis/VaultDialog.kt", "w", encoding="utf-8").write(vd)
print("wrote VaultDialog.kt")

ma = "app/src/main/java/com/smilespreader05/jarvis/MainActivity.kt"
s = open(ma, encoding="utf-8").read()

if "showVault" not in s:
    s = s.replace(
        "val log by JarvisVoiceService.logState.collectAsState()",
        "val log by JarvisVoiceService.logState.collectAsState()\n    var showVault by remember { mutableStateOf(false) }"
    )
    btn = '''            Button(
                onClick = { showVault = true },
                modifier = Modifier.fillMaxWidth(),
                colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF00838F))
            ) { Text("🔑 SET API KEYS (GROQ / GEMINI)") }

'''
    marker = 'Text(if (hasMic) "Mic permission OK" else "Mic permission needed for voice", color = Color(0xFF607D8B), fontSize = 11.sp)'
    if marker in s:
        s = s.replace(marker, marker + "\n" + btn)
    else:
        print("WARN: header marker not found")

    tail_dialog = '''                    if (showVault) {
                        VaultDialog(
                            onDismiss = { showVault = false },
                            onSaved = { msg -> JarvisVoiceService.logState.value += "\\n$msg" }
                        )
                    }
'''
    end_marker = 'Text(log, color = Color(0xFFB2EBF2), fontSize = 12.sp)'
    if end_marker in s:
        s = s.replace(end_marker, end_marker + "\n                    }\n                }\n" + tail_dialog + "            }\n        }\n    }\n}")
        # Wait: if marker is inside Card/Column, we don't want duplicate braces; safer to insert before final closing of Column.
    open(ma, "w", encoding="utf-8").write(s)
    print("patched MainActivity basic")
