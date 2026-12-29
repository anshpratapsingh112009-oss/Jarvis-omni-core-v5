files = {}

files["app/src/main/res/values/colors.xml"] = '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="ic_bg">#0A0E27</color>
</resources>
'''

files["app/src/main/res/drawable/ic_launcher_foreground.xml"] = '''<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#00E5FF"
        android:pathData="M54,28a26,26 0 1,0 0.1,0zM54,40a14,14 0 1,1 -0.1,0z"/>
    <path android:fillColor="#00E5FF" android:fillAlpha="0.4"
        android:pathData="M54,20a34,34 0 1,0 0.1,0zM54,26a28,28 0 1,1 -0.1,0z"/>
</vector>
'''

files["app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml"] = '''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/ic_bg"/>
    <foreground android:drawable="@drawable/ic_launcher_foreground"/>
</adaptive-icon>
'''

files["app/src/main/res/values/themes.xml"] = '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="Theme.Jarvis" parent="android:Theme.Material.NoActionBar">
        <item name="android:windowLightStatusBar">false</item>
        <item name="android:statusBarColor">@android:color/transparent</item>
        <item name="android:navigationBarColor">@android:color/transparent</item>
        <item name="android:windowLayoutInDisplayCutoutMode">shortEdges</item>
    </style>
</resources>
'''

for name, content in files.items():
    with open(name, "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", name)
