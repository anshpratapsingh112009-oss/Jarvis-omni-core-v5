path = "app/src/main/java/com/smilespreader05/jarvis/MainActivity.kt"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

old = "neural = NeuralBrain(vault)"
new = "neural = NeuralBrain(vault, reflex.hardware)"
if old in content:
    content = content.replace(old, new)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("patched MainActivity.kt")
else:
    print("ERROR: pattern not found — paste manually")
