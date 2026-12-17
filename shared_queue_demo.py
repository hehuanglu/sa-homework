"""Các consumer cạnh tranh trên một queue riêng cho câu 2."""
import argparse
import json
import pika
from common import connect

parser = argparse.ArgumentParser()
sub = parser.add_subparsers(dest="command", required=True)
consumer = sub.add_parser("consume")
consumer.add_argument("name")
publisher = sub.add_parser("publish")
publisher.add_argument("--count", type=int, default=9)
args = parser.parse_args()
connection = connect()
channel = connection.channel()
channel.exchange_declare(exchange="homework.shared-v2", exchange_type="fanout", durable=True)
channel.queue_declare(queue="homework.shared-v2", durable=True)
channel.queue_bind(queue="homework.shared-v2", exchange="homework.shared-v2")
if args.command == "publish":
    for i in range(1, args.count + 1):
        message = f"shared-{i:02d}"
        channel.basic_publish(exchange="homework.shared-v2", routing_key="", body=message)
        print(f"Đã gửi {message}", flush=True)
else:
    channel.basic_qos(prefetch_count=1)
    def callback(ch, method, properties, body):
        print(f"{args.name} nhận {body.decode()}", flush=True)
        ch.basic_ack(delivery_tag=method.delivery_tag)
    channel.basic_consume(queue="homework.shared-v2", on_message_callback=callback)
    print(f"{args.name} đang chờ trong queue chung", flush=True)
    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        channel.stop_consuming()
connection.close()
