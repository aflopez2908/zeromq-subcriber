#!/usr/bin/env python3
"""
publisher.py

Simula una máquina expendedora que envía eventos JSON via ZeroMQ (PUB).

Eventos soportados:
- inventory: {'stock': int, 'capacity': int}
- sale: {'item_id': str, 'amount': int}
- error: {'code': int, 'message': str}

Uso:
python publisher.py --id machine-1 --connect tcp://localhost:5556 --interval 2

"""
import argparse
import json
import random
import time
from datetime import datetime
import zmq


def now_iso():
    return datetime.utcnow().isoformat() + "Z"


def build_inventory(machine_id):
    capacity = random.choice([50, 80, 100])
    stock = random.randint(0, capacity)
    return {
        "machine_id": machine_id,
        "type": "inventory",
        "timestamp": now_iso(),
        "data": {"stock": stock, "capacity": capacity},
    }


def build_sale(machine_id):
    return {
        "machine_id": machine_id,
        "type": "sale",
        "timestamp": now_iso(),
        "data": {"item_id": f"paleta-{random.randint(1,6)}", "amount": 1},
    }


def build_error(machine_id):
    codes = [101, 202, 303]
    messages = ["motor_stall", "payment_failed", "temperature_sensor_fault"]
    i = random.randrange(len(codes))
    return {
        "machine_id": machine_id,
        "type": "error",
        "timestamp": now_iso(),
        "data": {"code": codes[i], "message": messages[i]},
    }


def main():
    parser = argparse.ArgumentParser(description="Vending machine publisher (ZeroMQ PUB)")
    parser.add_argument("--id", required=True, help="ID de la máquina (ej. machine-1)")
    parser.add_argument("--connect", default="tcp://localhost:5556", help="Dirección a conectar (SUB bind)")
    parser.add_argument("--interval", type=float, default=2.0, help="Intervalo entre eventos (s)")
    parser.add_argument("--mode", choices=["random","inventory-only"], default="random")
    args = parser.parse_args()

    ctx = zmq.Context()
    socket = ctx.socket(zmq.PUB)
    socket.connect(args.connect)

    # Pequeña espera para que el SUB tenga tiempo a subscribirse en demos locales
    time.sleep(1.0)

    try:
        while True:
            if args.mode == "inventory-only":
                msg = build_inventory(args.id)
            else:
                kind = random.choices(["inventory", "sale", "error"], weights=[0.2, 0.7, 0.1])[0]
                if kind == "inventory":
                    msg = build_inventory(args.id)
                elif kind == "sale":
                    msg = build_sale(args.id)
                else:
                    msg = build_error(args.id)

            payload = json.dumps(msg)
            socket.send_string(payload)
            print(f"[PUB {args.id}] enviado: {msg['type']} -> {payload}")
            time.sleep(args.interval)

    except KeyboardInterrupt:
        print("Publisher detenido por usuario")
    finally:
        socket.close()
        ctx.term()


if __name__ == "__main__":
    main()
