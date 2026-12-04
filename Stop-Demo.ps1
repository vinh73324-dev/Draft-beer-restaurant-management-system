$ErrorActionPreference='Stop'
$record=Join-Path $PSScriptRoot '.local/processes.json'
if(-not(Test-Path -LiteralPath $record)){Write-Host 'Khong co tien trinh demo do script ghi nhan.';exit}
foreach($item in (Get-Content -LiteralPath $record -Raw | ConvertFrom-Json)){
 $ownedProcess=Get-Process -Id $item.id -ErrorAction SilentlyContinue
 if($ownedProcess -and $ownedProcess.StartTime.ToString('o') -eq $item.start -and $ownedProcess.Path -eq $item.path){Stop-Process -Id $ownedProcess.Id;Write-Host "Da dung demo process $($item.id)."}
}
