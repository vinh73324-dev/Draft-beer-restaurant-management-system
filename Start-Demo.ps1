param([string]$PythonPath='', [string]$DatabaseUrl='', [string]$DemoPassword='', [int]$ApiPort=8000, [int]$WebPort=5173, [switch]$NoBrowser)
$ErrorActionPreference='Stop'
$taskRoot=$PSScriptRoot
$backendRoot=Join-Path $taskRoot 'backend'
if(-not $PythonPath){
 $taskPy=Get-Command py -ErrorAction SilentlyContinue
 if($taskPy){$PythonPath=$taskPy.Source}
 else {
  $taskPy=Get-Command python -ErrorAction SilentlyContinue
  if($taskPy -and $taskPy.Source -notmatch 'Microsoft\\WindowsApps'){$PythonPath=$taskPy.Source}
  else {
   $taskNode=Get-Command node -ErrorAction SilentlyContinue
   if($taskNode){$taskRuntime=Split-Path (Split-Path (Split-Path $taskNode.Source));$taskCandidate=Join-Path $taskRuntime 'python/python.exe';if(Test-Path -LiteralPath $taskCandidate){$PythonPath=$taskCandidate}}
  }
 }
}
if(-not $PythonPath){throw 'Can Python 3.12+. Cai Python hoac truyen -PythonPath duong-dan-python.exe.'}
$localRoot=Join-Path $taskRoot '.local';New-Item -ItemType Directory -Force $localRoot | Out-Null
$venvPython=Join-Path $backendRoot '.venv/Scripts/python.exe'
if(-not(Test-Path -LiteralPath $venvPython)){
 & $PythonPath -m venv (Join-Path $backendRoot '.venv')
 if($LASTEXITCODE -ne 0){throw 'Khong tao duoc virtualenv.'}
}
$dependencyFile=Join-Path $backendRoot 'requirements.lock.txt'
$dependencyHash=(Get-FileHash -LiteralPath $dependencyFile -Algorithm SHA256).Hash
$dependencyMarker=Join-Path $localRoot 'dependencies.sha256'
if(-not(Test-Path -LiteralPath $dependencyMarker) -or (Get-Content -LiteralPath $dependencyMarker -Raw).Trim() -ne $dependencyHash){
 & $venvPython -m pip install -r $dependencyFile
 if($LASTEXITCODE -ne 0){throw 'Cai dependencies that bai; kiem tra ket noi mang roi chay lai.'}
 Set-Content -LiteralPath $dependencyMarker -Value $dependencyHash
}
foreach($taskPort in @($ApiPort,$WebPort)){
 $taskSocket=New-Object Net.Sockets.TcpClient
 try{$taskSocket.Connect('127.0.0.1',$taskPort);throw "Cong $taskPort dang duoc dung. Chon -ApiPort/-WebPort khac; khong tu tat tien trinh khac."}
 catch [Net.Sockets.SocketException]{} finally{$taskSocket.Dispose()}
}
if($DatabaseUrl){$env:DATABASE_URL=$DatabaseUrl}
elseif(-not $env:DATABASE_URL -and -not(Test-Path -LiteralPath (Join-Path $backendRoot '.env'))){$env:DATABASE_URL='sqlite:///./restaurant.db'}
if($DemoPassword){$env:DEMO_PASSWORD=$DemoPassword}
elseif(-not $env:DEMO_PASSWORD){$env:DEMO_PASSWORD=Read-Host 'Dat mat khau cho tai khoan demo (it nhat 10 ky tu)'}
if($env:DEMO_PASSWORD.Length -lt 10){throw 'Mat khau demo can it nhat 10 ky tu.'}
Push-Location $backendRoot
try{
 & $venvPython -m alembic upgrade head
 if($LASTEXITCODE -ne 0){throw 'Migration that bai. Khong reset database.'}
 & $venvPython scripts/seed.py
 if($LASTEXITCODE -ne 0){throw 'Seed that bai.'}
 $env:BACKEND_URL="http://127.0.0.1:$ApiPort";$env:FRONTEND_PORT="$WebPort"
 $apiProcess=Start-Process -FilePath $venvPython -ArgumentList @('-m','uvicorn','app.main:app','--host','127.0.0.1','--port',"$ApiPort") -WorkingDirectory $backendRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $localRoot 'api.out.log') -RedirectStandardError (Join-Path $localRoot 'api.err.log')
 $webProcess=Start-Process -FilePath $venvPython -ArgumentList @('serve_frontend.py') -WorkingDirectory $backendRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $localRoot 'web.out.log') -RedirectStandardError (Join-Path $localRoot 'web.err.log')
 @($apiProcess,$webProcess)|ForEach-Object{@{id=$_.Id;start=$_.StartTime.ToString('o');path=$venvPython}}|ConvertTo-Json|Set-Content -LiteralPath (Join-Path $localRoot 'processes.json')
 $ready=$false
 for($i=0;$i -lt 20;$i++){try{Invoke-RestMethod "http://127.0.0.1:$ApiPort/health" | Out-Null;$ready=$true;break}catch{Start-Sleep -Milliseconds 500}}
 if(-not $ready){throw 'Backend chua san sang. Xem .local/api.err.log.'}
 Write-Host "Mo http://127.0.0.1:$WebPort - Tai khoan: tuyen, vinh, qanh, thungan, bep, quay."
 if(-not $NoBrowser){Start-Process "http://127.0.0.1:$WebPort"}
}finally{Pop-Location}
