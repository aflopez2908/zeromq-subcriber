#!/usr/bin/env python3
"""
server.py

ZeroMQ SUB server that recibe mensajes JSON de múltiples publishers (máquinas).

Clasifica eventos, registra errores y alerta cuando inventario < 20%.

Uso:
python server.py --bind tcp://*:5556

"""
import argparse
import json
import logging
from datetime import datetime
import zmq


def setup_logger(logfile=None):
    logger = logging.getLogger("vending_monitor")
    logger.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s %(levelname)s: %(message)s")

    sh = logging.StreamHandler()
    sh.setFormatter(fmt)
    logger.addHandler(sh)

    if logfile:
        fh = logging.FileHandler(logfile)
        fh.setFormatter(fmt)
        logger.addHandler(fh)

    return logger


def process_message(msg_json, logger):
    # message structure expected:
    # {"machine_id": str, "type": "inventory"|"sale"|"error", "timestamp": str, "data": {...}}
    mtype = msg_json.get("type")
    mid = msg_json.get("machine_id", "unknown")
    ts = msg_json.get("timestamp", datetime.utcnow().isoformat() + "Z")

    if mtype == "inventory":
        data = msg_json.get("data", {})
        stock = data.get("stock")
        capacity = data.get("capacity")
        if stock is None or capacity in (None, 0):
            logger.warning("[%s][inventory] datos incompletos: %s", mid, data)
            return
        pct = (stock / capacity) * 100
        logger.info("[%s][inventory] stock=%s capacity=%s (%.1f%%)", mid, stock, capacity, pct)
        if pct < 20:
            logger.warning("ALERTA: [%s] inventario bajo: %.1f%% (stock=%s/%s)", mid, pct, stock, capacity)
    elif mtype == "sale":
        data = msg_json.get("data", {})
        item = data.get("item_id")
        amount = data.get("amount", 1)
        logger.info("[%s][sale] item=%s amount=%s", mid, item, amount)
    elif mtype == "error":
        data = msg_json.get("data", {})
        code = data.get("code")
        message = data.get("message")
        logger.error("[%s][error] code=%s message=%s", mid, code, message)
    else:
        logger.warning("[%s] tipo de mensaje desconocido: %s", mid, mtype)


def main():
    parser = argparse.ArgumentParser(description="ZeroMQ SUB server for vending machines")
    parser.add_argument("--bind", default="tcp://*:5556", help="Bind address for SUB socket (ej. tcp://*:5556)")
    parser.add_argument("--logfile", help="Opcional: archivo para guardar logs")
    args = parser.parse_args()

    logger = setup_logger(args.logfile)

    ctx = zmq.Context()
    socket = ctx.socket(zmq.SUB)
    socket.bind(args.bind)
    # Subscribe to all messages
    socket.setsockopt_string(zmq.SUBSCRIBE, "")

    logger.info("Servidor SUB escuchando en %s", args.bind)

    try:
        while True:
            raw = socket.recv_string()
            try:
                parsed = json.loads(raw)
            except Exception as e:
                logger.warning("No se pudo parsear JSON: %s — raw=%s", e, raw)
                continue

            process_message(parsed, logger)

    except KeyboardInterrupt:
        logger.info("Servidor detenido por usuario")
    finally:
        socket.close()
        ctx.term()


if __name__ == "__main__":
    main()
