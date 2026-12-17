$ErrorActionPreference = 'Stop'
$root = "C:\Users\jimmy\AppData\Local\Temp\apk"
$proj = "$root\proj"
$bt   = "$root\bt\android-14"
$jar  = "$root\plat\android-34\android.jar"
$jh   = "$root\jdk\jdk-17.0.21.1+2"
$env:JAVA_HOME = $jh
$env:PATH = "$jh\bin;$env:PATH"

Push-Location $proj
if (Test-Path build) { Remove-Item build -Recurse -Force }
New-Item -ItemType Directory -Force -Path build\classes, build\gen, build\dex | Out-Null

Write-Host "== 1/6 aapt2 compile res"
& "$bt\aapt2.exe" compile --dir res -o build\res.zip
if ($LASTEXITCODE -ne 0) { throw "aapt2 compile failed" }

Write-Host "== 2/6 aapt2 link (assets 打包中，约 1-2 分钟)"
& "$bt\aapt2.exe" link -o build\base.apk -I $jar `
    --manifest AndroidManifest.xml `
    -A assets `
    -R build\res.zip `
    --java build\gen `
    --min-sdk-version 24 --target-sdk-version 34 --auto-add-overlay
if ($LASTEXITCODE -ne 0) { throw "aapt2 link failed" }

Write-Host "== 3/6 javac"
$srcs = @("src\com\buxue\riyu\MainActivity.java")
if (Test-Path build\gen\com\buxue\riyu\R.java) { $srcs += "build\gen\com\buxue\riyu\R.java" }
& "$jh\bin\javac.exe" -encoding UTF-8 -source 8 -target 8 -nowarn -classpath $jar -d build\classes $srcs 2>&1 | Out-Null
if ($LASTEXITCODE -ne 0) { throw "javac failed" }

Write-Host "== 4/6 d8"
& "$bt\d8.bat" --release --lib $jar --min-api 24 --output build\dex (Get-ChildItem build\classes -Recurse -Filter *.class | ForEach-Object { $_.FullName })
if ($LASTEXITCODE -ne 0) { throw "d8 failed" }

Write-Host "== 5/6 塞入 classes.dex + zipalign"
Copy-Item build\base.apk build\unsigned.apk -Force
Add-Type -AssemblyName System.IO.Compression.FileSystem
$zip = [System.IO.Compression.ZipFile]::Open((Resolve-Path build\unsigned.apk), 'Update')
$old = $zip.GetEntry("classes.dex"); if ($old) { $old.Delete() }
[System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip, (Resolve-Path build\dex\classes.dex), "classes.dex") | Out-Null
$zip.Dispose()
& "$bt\zipalign.exe" -f -p 4 build\unsigned.apk build\aligned.apk
if ($LASTEXITCODE -ne 0) { throw "zipalign failed" }

Write-Host "== 6/6 sign"
if (Test-Path out.apk) { Remove-Item out.apk -Force }
& "$bt\apksigner.bat" sign --ks app.jks --ks-key-alias JPWORD --ks-pass pass:yanye2026 --key-pass pass:yanye2026 --min-sdk-version 24 --v1-signing-enabled true --v2-signing-enabled true --out out.apk build\aligned.apk
if ($LASTEXITCODE -ne 0) { throw "sign failed" }
& "$bt\apksigner.bat" verify --min-sdk-version 24 out.apk
Pop-Location
Write-Host "OK -> $proj\out.apk  $((Get-Item "$proj\out.apk").Length) bytes"
