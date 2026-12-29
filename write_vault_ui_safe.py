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
        print("added API button")

    # Insert VaultDialog right after Text Console Card's closing or before Live Log Card
    live_marker = 'Text("Live Log", color = Color(0xFF00E5FF), fontSize = 13.sp)'
    if live_marker in s:
        # put dialog inside Column before the Live Log Card
        card_prefix = '            Card(shape = RoundedCornerShape(12.dp), colors = CardDefaults.cardColors(containerColor = Color(0xFF111631))) {\n                Column(Modifier.padding(10.dp)) {\n                    Text("Live Log"'
        dialog_code = '''            if (showVault) {
                VaultDialog(
                    onDismiss = { showVault = false },
                    onSaved = { msg -> JarvisVoiceService.logState.value += "\\n$msg" }
                )
            }

'''
        if card_prefix in s:
            s = s.replace(card_prefix, dialog_code + card_prefix)
            print("inserted VaultDialog")

    open(ma, "w", encoding="utf-8").write(s)
