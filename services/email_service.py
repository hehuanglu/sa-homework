from common import consume


def handle(event):
    print(f"[{event['id']}] Đã gửi email cho SV {event['student']} đăng ký {event['course']} (mô phỏng)", flush=True)


if __name__ == "__main__":
    consume("email", handle)
