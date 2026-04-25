# Configuración de la torre (Windows + 4070 Ti)

Guía de todo lo que hay que dejar montado en la torre para que el orquestador funcione. Está dividida en **dos fases**:

- **Fase 0 — Pruebas en la misma LAN**: lo mínimo para empezar a desarrollar y probar mientras el portátil Windows y la torre comparten red. Sin Tapo todavía.
- **Fase 1 — Acceso desde cualquier red**: cuando llegue el Tapo P115. Añade Tailscale, arranque automático y apagado remoto.

> **Setup**: torre Windows con NVIDIA 4070 Ti (servidor, ejecuta todo) + portátil Windows (cliente, abre el dashboard y opcionalmente SSH/RDP).

> Casi todo se hace una sola vez. Anota usuarios y rutas según vayas avanzando.

---

## Fase 0 — Pruebas en LAN

### 0.1 Cómo nos vamos a "conectar" a la torre

Tres canales de acceso, cada uno para una cosa. Todo el cliente es Windows nativo, sin instalar nada raro.

- **Dashboard del orquestador**: navegador del portátil → `http://<IP_LAN_torre>:3000`. Es el uso normal del día a día. Lo único que necesitas para usar la app.
- **Terminal remoto** (debug, instalar cosas, mover ficheros): **OpenSSH Server** activado en la torre + `ssh` que viene de serie en Windows 10/11.
- **Escritorio remoto** (cuando algo necesita GUI: ComfyUI, BIOS update, drivers): **Conexión a Escritorio remoto** (`mstsc.exe`) que viene preinstalado en Windows 10/11 Pro. Si tu portátil tiene Windows Home, descarga "**Escritorio remoto de Microsoft**" desde la Microsoft Store (gratis).

#### Activar OpenSSH Server en la torre

En PowerShell **como administrador** en la torre:

```powershell
Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0
Start-Service sshd
Set-Service -Name sshd -StartupType 'Automatic'
New-NetFirewallRule -Name sshd -DisplayName 'OpenSSH Server (sshd)' -Enabled True -Direction Inbound -Protocol TCP -Action Allow -LocalPort 22
```

Anota:

- IP LAN de la torre: `ipconfig` → `IPv4 Address` del adaptador Ethernet.
- Usuario Windows que vas a usar (mejor uno dedicado, p. ej. `videogen`).

#### Activar el cliente SSH en el portátil (si no estuviera)

Windows 10/11 trae el cliente OpenSSH incluido. Si `ssh -V` no responde en una PowerShell del portátil, actívalo:

```powershell
Add-WindowsCapability -Online -Name OpenSSH.Client~~~~0.0.1.0
```

Luego, desde el portátil:

```powershell
ssh videogen@192.168.1.XX
```

Para no escribir contraseña cada vez:

```powershell
# en el portátil
ssh-keygen -t ed25519                                                    # si no la tienes
type $env:USERPROFILE\.ssh\id_ed25519.pub | ssh videogen@192.168.1.XX `
  "powershell -NoProfile -Command \"if (-not (Test-Path \$env:USERPROFILE\.ssh)) { mkdir \$env:USERPROFILE\.ssh }; Add-Content -Path \$env:USERPROFILE\.ssh\authorized_keys -Value (\$input | Out-String).Trim()\""
```

Si el one-liner anterior te incomoda, hazlo a mano: copia el contenido de `C:\Users\<tu_user>\.ssh\id_ed25519.pub` (en el portátil) y pégalo como una línea nueva en `C:\Users\videogen\.ssh\authorized_keys` (en la torre, créalo si no existe).

> Para que `authorized_keys` lo respete OpenSSH en Windows, el archivo y la carpeta `.ssh` deben tener permisos restrictivos (solo el usuario propietario y SYSTEM). Si te da problemas, ejecuta en la torre:
>
> ```powershell
> icacls "$env:USERPROFILE\.ssh" /inheritance:r /grant:r "${env:USERNAME}:F" "SYSTEM:F"
> icacls "$env:USERPROFILE\.ssh\authorized_keys" /inheritance:r /grant:r "${env:USERNAME}:F" "SYSTEM:F"
> ```

#### Habilitar Escritorio Remoto en la torre

Configuración → Sistema → Escritorio remoto → **Activar**. Apunta el nombre del PC.

Desde el portátil: `Win+R` → `mstsc` → escribe `<NOMBRE_PC>` o la IP → conectar con el usuario `videogen`. Si te da error de "no se puede verificar la identidad", acepta el certificado.

---

### 0.2 BIOS — power-on automático

Aunque el Tapo aún no esté, déjalo configurado ya. Entras a la BIOS al arrancar (Supr o F2 según placa).

Busca alguna de estas opciones (varía por marca):

- **ASUS**: Advanced → APM Configuration → **Restore AC Power Loss = Power On**.
- **MSI**: Settings → Advanced → Wake Up Event Setup → **Resume By AC Power Loss = Enabled**.
- **Gigabyte**: BIOS Features → **AC BACK = Always On**.
- **ASRock**: Advanced → ACPI Configuration → **Restore on AC/Power Loss = Power On**.

Activa también, ya que estás:

- **Wake on LAN from S5** = Enabled (no lo vamos a usar en v1, pero queda listo si algún día montamos un relay).
- Desactiva **Fast Boot/Ultra Fast Boot** del firmware (no confundir con el de Windows; este de BIOS a veces salta el POST y rompe el power-on tras AC).

Guarda y sal.

---

### 0.3 Windows — comportamiento de energía y arranque

PowerShell admin:

```powershell
# Plan de energía: alto rendimiento
powercfg -setactive 8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c

# Nunca suspender, nunca apagar disco
powercfg -change -standby-timeout-ac 0
powercfg -change -hibernate-timeout-ac 0
powercfg -change -disk-timeout-ac 0
powercfg -change -monitor-timeout-ac 15

# Desactivar fast startup (rompe shutdown ordenado y a veces el power-on tras AC)
REG ADD "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Power" /V HiberbootEnabled /T REG_DWORD /D 0 /F

# Permitir el shutdown remoto (por si más adelante)
secedit /export /cfg C:\sec.cfg
# (opcional) editar C:\sec.cfg, añadir tu usuario a SeShutdownPrivilege y SeRemoteShutdownPrivilege
```

#### Inicio de sesión automático (importante)

Cuando el Tapo le dé corriente, Windows arranca pero **se queda en la pantalla de login** y nada se inicia hasta que alguien escriba la contraseña. Para que el dashboard quede accesible solo:

1. Abre `netplwiz` (Win+R → `netplwiz`).
2. Si no aparece el check "Los usuarios deben escribir...", primero:
   ```powershell
   REG ADD "HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\PasswordLess\Device" /V DevicePasswordLessBuildVersion /T REG_DWORD /D 0 /F
   ```
   y vuelve a abrir `netplwiz`.
3. Desmarca "Los usuarios deben escribir su nombre y contraseña...".
4. Te pide la contraseña del usuario `videogen` para guardarla.
5. Reinicia para verificar que entra solo al escritorio.

> Si el equipo tiene datos sensibles, considera cifrar el disco con BitLocker; el auto-login está OK porque la torre vive en casa.

---

### 0.4 Drivers NVIDIA + CUDA

- Descarga **NVIDIA Studio Driver** más reciente (más estable que Game Ready para workloads largos): https://www.nvidia.com/Download/index.aspx
- Comprueba en `nvidia-smi` (PowerShell) que ves la 4070 Ti y CUDA 12.x.
- No instales el toolkit CUDA suelto a menos que algo concreto lo pida; PyTorch trae sus binarios.

---

### 0.5 Software base

Instala en este orden. Todo lo que sea posible vía `winget` para no pelearte con instaladores:

```powershell
winget install --id Git.Git -e
winget install --id Python.Python.3.12 -e
winget install --id OpenJS.NodeJS.LTS -e            # Node 20 LTS
winget install --id Docker.DockerDesktop -e         # Para Redis
winget install --id Astral.Uv -e                    # Gestor de paquetes Python rápido
winget install --id Gyan.FFmpeg -e                  # FFmpeg con NVENC
winget install --id Microsoft.VisualStudioCode -e   # Opcional pero útil
```

Verifica:

```powershell
git --version
python --version          # 3.12.x
node --version            # v20.x
docker --version
uv --version
ffmpeg -hide_banner -encoders | findstr nvenc       # debe listar h264_nvenc, hevc_nvenc
```

Reinicia tras Docker Desktop. Asegúrate de que arranca solo al iniciar Windows (Settings de Docker → General → "Start Docker Desktop when you log in").

---

### 0.6 Herramientas IA locales

Crea una carpeta raíz para todo, p. ej. `C:\AI\`.

#### ComfyUI portable

1. Descarga el zip "Windows Portable" desde https://github.com/comfyanonymous/ComfyUI/releases.
2. Extrae a `C:\AI\ComfyUI_windows_portable\`.
3. Primer arranque: doble click en `run_nvidia_gpu.bat`. Debería abrir `http://127.0.0.1:8188`.
4. Para que escuche también en LAN/Tailscale, edita `run_nvidia_gpu.bat` y añade al final del comando: `--listen 0.0.0.0`.
5. Instala ComfyUI-Manager:
   ```powershell
   cd C:\AI\ComfyUI_windows_portable\ComfyUI\custom_nodes
   git clone https://github.com/ltdrdata/ComfyUI-Manager.git
   ```
   Reinicia ComfyUI. Tendrás un botón "Manager" en la UI para descargar modelos.
6. Modelos mínimos a bajar desde el Manager (busca por nombre):
   - **SDXL Base 1.0** (imagen base).
   - **Flux.1 [dev]** (imagen alta calidad, opcional).
   - **Wan 2.2 / Wan 2.6** T2V/I2V (vídeo local).
   - **4x-UltraSharp** o **4x_NMKD-Siax** (modelos de upscale para el workflow alternativo).
   - VAE y CLIP correspondientes (el Manager los marca como dependencias).

#### Flowframes

1. Descarga la versión gratuita >= 1.41 desde https://nmkd.itch.io/flowframes (botón "No thanks, just take me to the downloads").
2. Instala en `C:\AI\Flowframes\`.
3. Primer arranque: descarga el modelo **RIFE** dentro de la app.
4. Verifica el CLI:
   ```powershell
   C:\AI\Flowframes\FlowframesCmd.exe --help
   ```

#### Video2X

```powershell
# Opción A: pip (recomendado, se actualiza fácil)
pip install video2x

# Verifica
video2x --help
```

Si falla algún binario nativo (Real-ESRGAN ncnn-Vulkan), descarga el portable desde https://github.com/k4yt3x/video2x/releases y apunta `VIDEO2X_BIN` al `.exe`.

#### Piper TTS (opcional, para voz local 100 % gratis)

```powershell
pip install piper-tts
mkdir C:\AI\Piper\voices
# Descarga voces en español desde https://huggingface.co/rhasspy/piper-voices
# Ejemplo: es_ES-mls_10246-low.onnx + .json al directorio anterior
```

---

### 0.7 Firewall

PowerShell admin (abre solo lo que vas a usar; Tailscale gestiona su propio tráfico):

```powershell
New-NetFirewallRule -DisplayName "VideoGen Dashboard"  -Direction Inbound -Protocol TCP -LocalPort 3000 -Action Allow -Profile Private,Domain
New-NetFirewallRule -DisplayName "VideoGen API"        -Direction Inbound -Protocol TCP -LocalPort 8000 -Action Allow -Profile Private,Domain
New-NetFirewallRule -DisplayName "ComfyUI"             -Direction Inbound -Protocol TCP -LocalPort 8188 -Action Allow -Profile Private,Domain
```

> Nota `Profile Private,Domain` (NO Public). Si Windows ha clasificado tu red como "Pública", cámbialo a "Privada": Settings → Network → Properties → "Network profile type: Private".

---

### 0.8 Clonado del repo y arranque manual

Cuando el orquestador esté implementado y subido a Git:

```powershell
mkdir C:\AI\Video-Gen
cd C:\AI\Video-Gen
git clone <repo_url> .
copy .env.example .env
notepad .env                                          # rellena claves cloud opcionales

uv sync                                               # instala backend
docker compose up -d redis                            # Redis en 6379

# 3 procesos en 3 terminales (o 3 ventanas Windows Terminal)
uv run uvicorn apps.api.main:app --host 0.0.0.0 --port 8000
uv run arq apps.worker.main.WorkerSettings
cd apps\web && npm install && npm run dev -- -H 0.0.0.0 -p 3000
```

Desde el portátil: `http://192.168.1.XX:3000`. Si carga el dashboard, Fase 0 lista.

---

## Fase 1 — Acceso desde cualquier red (cuando llegue el Tapo)

### 1.1 Tapo P115 + verificar power-on

1. Conecta el Tapo a la pared y la torre al Tapo.
2. Empareja el Tapo con la app móvil (instrucciones en su caja).
3. Apaga el enchufe desde la app → la torre se queda sin corriente.
4. Enciéndelo desde la app → la torre debe arrancar sola en 30-60 s gracias al BIOS de la Fase 0.
5. Si no arranca: revisa BIOS (`AC Power Loss = On`), prueba a desactivar también "Deep Sleep" si tu placa lo tiene.

### 1.2 Tailscale

1. Crea cuenta gratis en https://tailscale.com (con Google/GitHub).
2. En la torre:
   ```powershell
   winget install --id tailscale.tailscale -e
   tailscale up
   ```
   Sigue el enlace para autenticar.
3. En el portátil:
   ```powershell
   winget install --id tailscale.tailscale -e
   tailscale up
   ```
   Login con la misma cuenta.
4. En el panel admin de Tailscale (https://login.tailscale.com/admin/machines):
   - Renombra la torre a `tower` o `videogen-tower`.
   - Activa **MagicDNS** (Settings → DNS → Enable MagicDNS).
   - (Opcional) marca la torre como **machine key never expires** para que no te pida re-login.
5. Ahora desde el portátil (esté donde esté) puedes hacer:
   ```powershell
   ssh videogen@tower
   start http://tower:3000
   ```

### 1.3 Servicios al arranque (sin login interactivo)

Para que tras el power-on todo arranque solo. Tres servicios a registrar:

#### Opción simple: Task Scheduler

Crear 3 tareas (Computer Management → Task Scheduler → Create Task), cada una con:

- **Trigger**: At log on of user `videogen` (combinado con auto-login de la Fase 0.3).
- **Action**: Start a program → comando correspondiente.
- **Settings**: "Run whether user is logged on or not" si no quieres consola visible.

Comandos:

| Tarea       | Comando                                                                                                |
| ----------- | ------------------------------------------------------------------------------------------------------ |
| ComfyUI     | `C:\AI\ComfyUI_windows_portable\run_nvidia_gpu.bat`                                                    |
| API         | `C:\Users\videogen\.local\bin\uv.exe run uvicorn apps.api.main:app --host 0.0.0.0 --port 8000`         |
| Worker      | `C:\Users\videogen\.local\bin\uv.exe run arq apps.worker.main.WorkerSettings`                          |
| Web         | `cmd /c "cd /d C:\AI\Video-Gen\apps\web && npm run start -- -H 0.0.0.0 -p 3000"`                       |

> Para el Web en producción primero `npm run build` una sola vez y luego usa `npm run start` (no `dev`).

> Redis se levanta solo si Docker Desktop está marcado como "Start at login" y `docker-compose.yml` tiene `restart: unless-stopped` en el servicio.

#### Opción robusta: NSSM (servicios Windows)

Si quieres que corran como servicios Windows reales (no dependen de log-on):

```powershell
winget install --id NSSM.NSSM -e
nssm install VideoGenAPI    "C:\Users\videogen\.local\bin\uv.exe" "run uvicorn apps.api.main:app --host 0.0.0.0 --port 8000"
nssm install VideoGenWorker "C:\Users\videogen\.local\bin\uv.exe" "run arq apps.worker.main.WorkerSettings"
nssm install VideoGenWeb    "C:\Program Files\nodejs\node.exe"    "C:\AI\Video-Gen\apps\web\node_modules\next\dist\bin\next start -H 0.0.0.0 -p 3000"
nssm install ComfyUI        "C:\AI\ComfyUI_windows_portable\python_embeded\python.exe" "-s C:\AI\ComfyUI_windows_portable\ComfyUI\main.py --listen 0.0.0.0"

nssm start VideoGenAPI
nssm start VideoGenWorker
nssm start VideoGenWeb
nssm start ComfyUI
```

Decide cuál te encaja: Task Scheduler es más sencillo y permite ver consolas; NSSM es más limpio para producción.

### 1.4 Apagado remoto desde el dashboard

El endpoint `POST /tower/sleep` ejecuta:

```powershell
shutdown /s /t 30 /c "Apagado solicitado desde dashboard"
```

Para que funcione sin contraseña adicional, el proceso del API tiene que correr bajo el usuario `videogen`, que ya tiene `SeShutdownPrivilege` por defecto al ser parte del grupo Users. No hace falta nada más.

Tras apagarse, opcionalmente abres la app Tapo y cortas corriente.

---

## Comprobación final (checklist)

Marca cuando cada cosa funcione:

- [ ] SSH desde el portátil a la torre por LAN.
- [ ] RDP a la torre desde el portátil.
- [ ] BIOS con `AC Power Loss = On` (probar quitando y poniendo el cable de red eléctrica una vez).
- [ ] Auto-login configurado: tras reinicio, entra al escritorio sin teclear contraseña.
- [ ] `nvidia-smi` muestra la 4070 Ti.
- [ ] `ffmpeg -encoders | findstr nvenc` lista `h264_nvenc`.
- [ ] ComfyUI accesible en `http://<ip>:8188` desde el portátil (LAN).
- [ ] `FlowframesCmd.exe --help` responde.
- [ ] `video2x --help` responde.
- [ ] Docker Desktop arranca al iniciar Windows. `docker ps` muestra Redis (cuando esté el repo).
- [ ] `http://<ip>:3000` carga el dashboard desde el portátil.
- [ ] (Fase 1) Tapo enciende y la torre arranca sola.
- [ ] (Fase 1) Tailscale: `ssh videogen@tower` funciona desde fuera de casa.
- [ ] (Fase 1) Tras power-on por Tapo, todos los servicios arrancan solos y `http://tower:3000` responde sin tocar nada en la torre.
- [ ] Botón "Apagar torre" del dashboard funciona.

---

## Troubleshooting rápido

- **No carga el dashboard desde el portátil (LAN)**: red de Windows clasificada como "Pública" → cambia a "Privada" en ambos equipos; o el firewall bloquea 3000/8000.
- **`http://tower:3000` no resuelve**: MagicDNS no activado, o el portátil no está conectado a Tailscale.
- **Tras power-on Windows arranca pero los servicios no**: auto-login no funcionó, o las Task Scheduler tienen "Only when user is logged on" pero el login no completó.
- **ComfyUI no carga modelos**: rutas dentro de `models/` mal; usa Manager para reubicar.
- **NVENC falla en MoviePy**: instala FFmpeg de gyan.dev (winget), no el de Conda; verifica `ffmpeg -encoders`.
- **Video2X no encuentra GPU**: actualiza driver NVIDIA y reinicia.
- **Apagado remoto no apaga**: revisa que el proceso del API corra bajo `videogen` y ese usuario tenga el privilegio de shutdown (lo tiene por defecto en cuentas locales no-server).
- **Tras shutdown la torre no se queda apagada**: BIOS con "Wake on USB" o "Wake on RTC" activado; desactívalos.
