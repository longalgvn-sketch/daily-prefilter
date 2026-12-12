# Start Qwen4-35B (GPU cap via --fit-target 7900, ~7.4GB), re-score one daily file, stop the server.
# usage: powershell -File run_rescore.ps1 -Src <daily.md> -Out <out.md>
param([Parameter(Mandatory)][string]$Src, [Parameter(Mandatory)][string]$Out)
$here = $PSScriptRoot
$image = 'ghcr.io/ggml-org/llama.cpp:server-cuda'
$start = Get-Date
docker rm -f qwen-thu-srv 2>$null | Out-Null
docker run -d --name qwen-thu-srv --gpus all --memory 11g --memory-swap 12g --cpus 8 `
    -p 127.0.0.1:18089:8080 -v qwen4-thu:/models:ro $image `
    -m /models/qwen4.gguf -c 16384 -np 1 -t 8 --fit on --fit-target 7900 | Out-Null
$t0 = Get-Date
while ($true) {
    try { Invoke-RestMethod http://127.0.0.1:18089/health -TimeoutSec 3 | Out-Null; break } catch {}
    if ((docker inspect qwen-thu-srv --format '{{.State.Running}}') -ne 'true' -or ((Get-Date) - $t0).TotalSeconds -gt 600) { docker logs --tail 20 qwen-thu-srv; break }
    Start-Sleep 5
}
try { python -I "$here\rescore.py" $Src $Out }
finally {
    "GPU used now: $(nvidia-smi --query-gpu=memory.used --format=csv,noheader) ; container RAM: $(docker stats --no-stream --format '{{.MemUsage}}' qwen-thu-srv)"
    docker stop qwen-thu-srv | Out-Null; docker rm qwen-thu-srv | Out-Null
    $e = @(Get-WinEvent -FilterHashtable @{LogName='System'; ProviderName='nvlddmkm','Display'; StartTime=$start} -ErrorAction SilentlyContinue | Where-Object { $_.Level -le 3 })
    "Display/driver errors during run: $($e.Count)"
}
