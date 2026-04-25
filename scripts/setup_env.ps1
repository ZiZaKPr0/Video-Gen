param()

Write-Host "[setup_env] Inicializando entorno Video-Gen..."

if (-not (Test-Path ".env")) {
  Copy-Item ".env.example" ".env"
  Write-Host "[setup_env] .env creado desde .env.example"
}

Write-Host "[setup_env] Verificando herramientas..."
$tools = @('python', 'node', 'docker', 'uv', 'ffmpeg')
foreach ($tool in $tools) {
  $exists = Get-Command $tool -ErrorAction SilentlyContinue
  if (-not $exists) {
    Write-Warning "Falta herramienta requerida: $tool"
  }
}

Write-Host "[setup_env] Listo. Ejecuta: uv sync"
