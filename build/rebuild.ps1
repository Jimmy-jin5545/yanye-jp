$ErrorActionPreference = 'Stop'
$src  = "C:\Users\jimmy\Desktop\study\Doubao\言叶"
$root = "$env:TEMP\apk"
$proj = "$root\proj"
$bt   = "$root\bt\android-14"
$jar  = "$root\plat\android-34\android.jar"
$jh   = "$root\jdk\jdk-17.0.21.1+2"
$py   = "C:\Users\jimmy\AppData\Local\Programs\Python\Python312\python.exe"
$env:JAVA_HOME = $jh
$env:PATH = "$jh\bin;$env:PATH"

# 同步源码与资源（清单、Java、网页、数据）
Copy-Item "$src\build\AndroidManifest.xml" "$proj\AndroidManifest.xml" -Force
Copy-Item "$src\build\MainActivity.java"   "$proj\src\com\buxue\riyu\MainActivity.java" -Force
Copy-Item "$src\日语背单词原型.html"        "$proj\assets\index.html" -Force
Copy-Item "$src\data\*.js"                  "$proj\assets\data\" -Force

# 同步音频：只补 v\ 里新增的 mp3（19492 个全量覆盖太慢）
$dstV = "$proj\assets\v"
if (-not (Test-Path $dstV)) { New-Item -ItemType Directory -Force -Path $dstV | Out-Null }
robocopy "$src\v" $dstV *.mp3 /XO /NJH /NJS /NDL /NP /NFL > $null
if ($LASTEXITCODE -ge 8) { throw "同步音频失败 ($LASTEXITCODE)" }

Push-Location $proj
New-Item -ItemType Directory -Force -Path build\classes, build\gen, build\dex | Out-Null

Write-Host "== 1/6 aapt2 compile"
& "$bt\aapt2.exe" compile --dir res -o build\res.zip
if ($LASTEXITCODE -ne 0) { throw "compile failed" }

Write-Host "== 2/6 aapt2 link (不带 -A assets)"
& "$bt\aapt2.exe" link -o build\base.apk -I $jar --manifest AndroidManifest.xml -R build\res.zip --java build\gen --min-sdk-version 24 --target-sdk-version 34 --auto-add-overlay
if ($LASTEXITCODE -ne 0) { throw "link failed" }

Write-Host "== 3/6 javac"
$srcs = @("src\com\buxue\riyu\MainActivity.java")
if (Test-Path build\gen\com\buxue\riyu\R.java) { $srcs += "build\gen\com\buxue\riyu\R.java" }
& "$jh\bin\javac.exe" -encoding UTF-8 -source 8 -target 8 -nowarn -classpath $jar -d build\classes $srcs
if ($LASTEXITCODE -ne 0) { throw "javac failed" }

Write-Host "== 4/6 d8"
& "$bt\d8.bat" --release --lib $jar --min-api 24 --output build\dex (Get-ChildItem build\classes -Recurse -Filter *.class | ForEach-Object { $_.FullName })
if ($LASTEXITCODE -ne 0) { throw "d8 failed" }

Write-Host "== 5/6 组装 zip（含 19491 mp3，约 1-2 分钟）"
& $py mkapk.py
if ($LASTEXITCODE -ne 0) { throw "mkapk failed" }

Write-Host "== 6/6 zipalign + sign"
& "$bt\zipalign.exe" -f -p 4 build\unsigned.apk build\aligned.apk
if ($LASTEXITCODE -ne 0) { throw "zipalign failed" }
if (Test-Path signed.apk) { Remove-Item signed.apk -Force }
& "$bt\apksigner.bat" sign --ks app.jks --ks-key-alias JPWORD --ks-pass pass:yanye2026 --key-pass pass:yanye2026 --min-sdk-version 24 --v1-signing-enabled true --v2-signing-enabled true --out signed.apk build\aligned.apk
if ($LASTEXITCODE -ne 0) { throw "sign failed" }
& "$bt\apksigner.bat" verify --min-sdk-version 24 signed.apk
Pop-Location

Copy-Item "$proj\signed.apk" "$src\言叶.apk" -Force
Write-Host "OK -> 言叶.apk $((Get-Item "$src\言叶.apk").Length) bytes"
