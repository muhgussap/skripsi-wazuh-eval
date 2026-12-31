import socket

ports = [21, 25, 53, 80, 110, 111, 123, 143, 389, 443, 465, 587, 631, 993, 995]
open_p, closed_p = [], []
for p in ports:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(0.5)
    rc = s.connect_ex(("127.0.0.1", p))
    s.close()
    (open_p if rc == 0 else closed_p).append(p)
print(f"checked={len(ports)} open={open_p} closed={len(closed_p)}")
