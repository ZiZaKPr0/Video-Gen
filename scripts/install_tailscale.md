# Instalar Tailscale (torre + portatil)

## Torre y portatil Windows

```powershell
winget install --id tailscale.tailscale -e
tailscale up
```

Inicia sesion con la misma cuenta en ambos equipos.
Activa MagicDNS en https://login.tailscale.com/admin/dns.

Acceso esperado:
- Dashboard: http://tower:3000
- SSH: ssh videogen@tower
