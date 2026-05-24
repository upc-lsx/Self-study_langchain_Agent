#!/usr/bin/env python3
import socket
import requests
from dns.resolver import resolve, Resolver

# 1. 智能解析：用公共 DNS 获取真实 IP（强制 IPv4，避开云服务器 IPv6 路由问题）
def get_real_ip(domain):
    resolver = Resolver()
    resolver.nameservers = ['8.8.8.8', '1.1.1.1', '114.114.114.114']
    resolver.timeout = 5
    resolver.lifetime = 10
    try:
        # 只查 A 记录（IPv4）
        answers = resolver.resolve(domain, 'A')
        return answers[0].address
    except Exception as e:
        raise ConnectionError(f"❌ 公共 DNS 解析 {domain} 失败: {e}")

# 2. 猴子补丁：拦截 requests 的底层 DNS 查询
_target_domain = 'img.scdn.io'
_original_getaddrinfo = socket.getaddrinfo

def _patched_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
    # 当 requests 尝试解析目标域名时，直接返回我们查到的 IP
    if host == _target_domain:
        ip = get_real_ip(host)  # 每次查询获取最新 IP（CDN 可能调度）
        # 强制使用 IPv4 + 流式套接字
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, '', (ip, port))]
    # 其他域名走系统默认解析
    return _original_getaddrinfo(host, port, family, type, proto, flags)

# 3. 应用补丁
socket.getaddrinfo = _patched_getaddrinfo

# ============ 正式请求 ============
url = f'https://{_target_domain}/api/v1.php'
file_path = '/data/lsx/ai/ziliao/food1.png'

try:
    with open(file_path, 'rb') as f:
        files = {'image': f}
        data = {'cdn_domain': _target_domain}
        # 注意：URL 仍用域名，requests 会正常发送 SNI 和 Host 头
        response = requests.post(url, files=files, data=data, timeout=30)
        
    print("✅ 上传成功:")
    print(response.json())
except Exception as e:
    print(f"❌ 请求失败: {type(e).__name__} - {e}")