# Register (or -Undo remove) one hidden daily task MAY3_rescore35 at 07:45 via chay_an.py (pythonw + CREATE_NO_WINDOW).
# Touches no other task. Undo: powershell -File dat_lich.ps1 -Undo
param([switch]$Undo)
$ErrorActionPreference = 'Stop'
$name = 'MAY3_rescore35'
if ($Undo) { Unregister-ScheduledTask -TaskName $name -Confirm:$false; "removed $name"; return }
$pyw = 'C:\Users\Admin\AppData\Local\Programs\Python\Python312\pythonw.exe'
$py  = 'C:\Users\Admin\AppData\Local\Programs\Python\Python312\python.exe'
$arg = '"C:\code\_dieu_hanh\tools\chay_an\chay_an.py" "' + $py + '" -I "C:\code\rescore35\daily.py"'
$action  = New-ScheduledTaskAction -Execute $pyw -Argument $arg -WorkingDirectory 'C:\code\rescore35'
$trigger = New-ScheduledTaskTrigger -Daily -At '07:45'
$set = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 30) -Hidden
Register-ScheduledTask -TaskName $name -TaskPath '\' -Action $action -Trigger $trigger -Settings $set -Description 'Re-score daily-prefilter top 5 with Qwen4-35B (May 3). Undo: C:\code\rescore35\dat_lich.ps1 -Undo' | Out-Null
"registered $name"
