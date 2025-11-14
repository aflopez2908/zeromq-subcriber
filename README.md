# Sistema de monitoreo de máquinas expendedoras con ZeroMQ

Este repositorio contiene un ejemplo simple donde múltiples máquinas (publishers) envían eventos JSON a un servidor central (subscriber) usando ZeroMQ (PUB/SUB).

Características:
- Eventos: inventory, sale, error
- Servidor central que clasifica eventos y muestra alertas cuando el inventario < 20%

Requisitos
- Python 3.8+
- Windows (PowerShell) o Linux/macOS

Instalación (PowerShell)

```powershell
# Sitúate en la carpeta del proyecto
cd "d:\public subscribe"

# Crear un entorno virtual (opcional pero recomendado)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Instalar dependencias
python -m pip install -r requirements.txt
```

Ejecutar el servidor SUB

```powershell
python server.py --bind tcp://*:5556 --logfile monitor.log
```

Ejecutar una máquina (publisher) simulada

```powershell
python publisher.py --id machine-1 --connect tcp://localhost:5556 --interval 2
```

Puedes iniciar varias máquinas en diferentes consolas cambiando `--id` (ej. machine-2, machine-3).

Notas
- El servidor hace `bind` en la dirección indicada y los publishers `connect` a esa dirección.
- En demos locales puede que se pierdan los primeros mensajes PUB si el SUB aún no se ha subscribido; por eso los publishers esperan 1s antes de empezar a enviar.
- Para producción conviene robustecer: reconexión, persistencia, autenticación y métricas.

Extensiones sugeridas
- Guardar métricas en una base de datos o TSDB
- Enviar notificaciones (email/Slack) cuando ocurra un error crítico o inventario bajo
- UI de dashboard para ver estado en tiempo real

