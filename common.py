"""Kết nối RabbitMQ và các thao tác chung cho bài tập."""
import json
import os
import pika

EXCHANGE = "homework.registration"
SERVICES = ("email", "tuition", "schedule")


def connect():
    url = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/%2F")
    return pika.BlockingConnection(pika.URLParameters(url))


def setup(channel):
    channel.exchange_declare(exchange=EXCHANGE, exchange_type="fanout", durable=True)
    for service in SERVICES:
        bind(channel, service)


def bind(channel, service):
    queue = f"homework.{service}"
    channel.queue_declare(queue=queue, durable=True)
    channel.queue_bind(queue=queue, exchange=EXCHANGE)
    return queue


def consume(service, handler):
    connection = connect()
    channel = connection.channel()
    setup(channel)
    queue = bind(channel, service)
    channel.basic_qos(prefetch_count=1)

    def callback(ch, method, properties, body):
        event = json.loads(body)
        handler(event)
        ch.basic_ack(delivery_tag=method.delivery_tag)

    channel.basic_consume(queue=queue, on_message_callback=callback)
    print(f"{service}: đang chờ thông báo", flush=True)
    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        channel.stop_consuming()
    finally:
        connection.close()
