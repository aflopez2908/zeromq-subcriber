# Qué se hizo

Este documento resume las acciones realizadas en el ejercicio de monitoreo con ZeroMQ.

Resumen de artefactos creados

- `publisher.py` — Simulador de máquina expendedora que publica eventos JSON (tipos: `inventory`, `sale`, `error`) usando ZeroMQ (PUB).
- `server.py` — Servidor central (SUB) que recibe y clasifica mensajes; registra errores y lanza una alerta cuando el inventario está por debajo del 20%.
- `requirements.txt` — Lista mínima de dependencias (actualmente `pyzmq>=25.0.0`).
- `README.md` — Instrucciones de instalación y uso básicas.

Verificación realizada

- Se creó un entorno virtual con `python -m venv .venv` y se instaló `pyzmq` con `python -m pip install -r requirements.txt`.
- Ejemplo de verificación: al instalar y ejecutar `python -c "import zmq; print(zmq.__version__)"` se obtuvo una versión instalada (por ejemplo `pyzmq 27.1.0`).

Prueba rápida (demo local)

1. En una terminal PowerShell, arrancar el servidor:

```powershell
python server.py --bind tcp://*:5556 --logfile monitor.log
```

2. En otra terminal arrancar un publisher:

```powershell
python publisher.py --id machine-1 --connect tcp://localhost:5556 --interval 2
```

3. Observar que el servidor recibe y clasifica eventos; revisar `monitor.log` para persistencia básica de logs.

Notas y siguientes pasos

- En producción conviene añadir persistencia (BD/TSDB), notificaciones (email/Slack) para alertas, reconexión y autenticación.
- Se recomiendan pruebas automáticas e integración continua para validar cambios.
