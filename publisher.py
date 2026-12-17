import argparse
import json
import uuid
import pika
from common import EXCHANGE, connect, setup

parser = argparse.ArgumentParser(description="Gửi thông báo đăng ký môn")
parser.add_argument("student")
parser.add_argument("course")
parser.add_argument("credits", type=int)
parser.add_argument("--id", default=None, help="Mã thông báo; dùng lại khi gửi lại")
args = parser.parse_args()
if args.credits <= 0:
    parser.error("Số tín chỉ phải lớn hơn 0")
event = {"id": args.id or str(uuid.uuid4()), "student": args.student,
         "course": args.course, "credits": args.credits}
connection = connect()
channel = connection.channel()
setup(channel)
channel.confirm_delivery()
channel.basic_publish(exchange=EXCHANGE, routing_key="", body=json.dumps(event),
                      properties=pika.BasicProperties(delivery_mode=2), mandatory=True)
print("Đã gửi:", json.dumps(event, ensure_ascii=False))
connection.close()
