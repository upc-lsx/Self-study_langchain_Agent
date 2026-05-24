# import requests
# from fastapi import APIRouter, UploadFile, File, HTTPException

# router = APIRouter()

# @router.post("/oss/presign")
# async def upload_image(file: UploadFile = File(...)):
#     """上传图片到免费图床"""
#     try:
#         # 读取文件内容
#         file_bytes = await file.read()
#         file_name = file.filename
        
#         # 准备转发请求到图床
#         files = {
#             'image': (file_name, file_bytes, file.content_type or 'application/octet-stream')
#         }
#         data = {'cdn_domain': "cloudflarecnimg.scdn.io"}
        
#         response = requests.post(
#             "https://img.scdn.io/api/v1.php",
#             files=files,
#             data=data,
#             timeout=30
#         )
#         response.raise_for_status()
#         result = response.json()
#         uploaded_url = result.get('url') #or result.get('data', {}).get('url')
        
#         if not uploaded_url:
#             raise HTTPException(status_code=500, detail="图片上传失败，未返回有效URL")
        
#         # 保持与原接口一致的返回格式
#         return {
#             "uploadUrl": uploaded_url,
#             "contentType": file.content_type,
#             "accessUrl": uploaded_url
#         }
#     except requests.RequestException as e:
#         raise HTTPException(status_code=502, detail=f"图床服务请求失败: {str(e)}")
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"上传失败: {str(e)}")

# import requests
# from fastapi import APIRouter, UploadFile, File, HTTPException
# import logging

# logger = logging.getLogger("personal_chief")
# router = APIRouter()

# @router.post("/oss/presign")
# async def upload_image(file: UploadFile = File(...)):
#     """上传图片到免费图床"""
#     try:
#         file_bytes = await file.read()
#         file_name = file.filename
        
#         files = {
#             'image': (file_name, file_bytes, file.content_type or 'application/octet-stream')
#         }
#         data = {'cdn_domain': "cloudflarecnimg.scdn.io"}
        
#         # 增加浏览器请求头，防止被图床拦截
#         headers = {
#             'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
#             'Accept': 'application/json',
#             'Referer': 'https://img.scdn.io/'
#         }
        
#         logger.info(f"正在上传图片到免费图床: {file_name}")
#         response = requests.post(
#             "https://img.scdn.io/api/v1.php",
#             files=files,
#             data=data,
#             headers=headers,
#             timeout=30
#         )
#         response.raise_for_status()
        
#         result = response.json()
#         logger.info(f"图床返回结果: {result}")
        
#         uploaded_url = result.get('url') or result.get('data', {}).get('url')
#         if not uploaded_url:
#             raise HTTPException(status_code=500, detail=f"图片上传失败，图床未返回URL: {result}")
            
#         return {
#             "uploadUrl": uploaded_url,
#             "contentType": file.content_type,
#             "accessUrl": uploaded_url
#         }
        
#     except requests.exceptions.RequestException as e:
#         logger.error(f"请求图床服务异常: {str(e)}")
#         raise HTTPException(status_code=502, detail=f"图床服务请求失败: {str(e)}")
#     except Exception as e:
#         logger.error(f"上传处理异常: {str(e)}")
#         raise HTTPException(status_code=500, detail=f"上传失败: {str(e)}")


#!/usr/bin/env python3
import socket
import requests
from dns.resolver import Resolver, NXDOMAIN, NoAnswer, Timeout
from fastapi import APIRouter, UploadFile, File, HTTPException
import logging
import asyncio

logger = logging.getLogger("personal_chief")
router = APIRouter()

# ============ 🛠️ DNS 容错模块（模块加载时执行一次） ============

def _setup_dns_patch(target_domains: list[str]):
    """
    猴子补丁：拦截指定域名的 DNS 解析，强制使用公共 DNS 获取真实 IP
    解决：运营商 DNS 污染 / 多级 CNAME 解析失败 / 云服务器 TCP 53 拦截
    """
    _original_getaddrinfo = socket.getaddrinfo
    _dns_cache: dict[str, str] = {}  # 简单内存缓存，避免重复查询
    
    def _resolve_with_public_dns(domain: str) -> str:
        """使用公共 DNS 解析域名，强制返回 IPv4"""
        if domain in _dns_cache:
            return _dns_cache[domain]
        
        resolver = Resolver()
        resolver.nameservers = ['8.8.8.8', '1.1.1.1', '114.114.114.114']
        resolver.timeout = 5
        resolver.lifetime = 10
        
        try:
            # 只查 A 记录（IPv4），避免云服务器无 IPv6 路由导致超时
            answers = resolver.resolve(domain, 'A')
            ip = answers[0].address
            _dns_cache[domain] = ip
            logger.debug(f"🔍 公共 DNS 解析 {domain} → {ip}")
            return ip
        except (NXDOMAIN, NoAnswer):
            logger.error(f"❌ 域名不存在或无 A 记录: {domain}")
            raise
        except Timeout:
            logger.warning(f"⏱️ 公共 DNS 解析超时: {domain}，回退系统解析")
            raise
        except Exception as e:
            logger.error(f"❌ 公共 DNS 解析异常 {domain}: {e}")
            raise

    def _patched_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
        # 仅拦截目标域名，其他域名走系统默认解析
        if host in target_domains:
            try:
                ip = _resolve_with_public_dns(host)
                # 强制返回 IPv4 + 流式套接字，兼容 requests/urllib3
                return [(socket.AF_INET, socket.SOCK_STREAM, 6, '', (ip, port))]
            except Exception:
                # 解析失败时降级回系统默认行为，避免完全不可用
                logger.warning(f"⚠️  补丁解析失败 {host}，回退系统 DNS")
                return _original_getaddrinfo(host, port, family, type, proto, flags)
        return _original_getaddrinfo(host, port, family, type, proto, flags)

    # 应用补丁
    socket.getaddrinfo = _patched_getaddrinfo
    logger.info(f"✅ DNS 补丁已应用，监控域名: {target_domains}")

# 🚀 模块加载时初始化补丁（只执行一次）
_setup_dns_patch(target_domains=[
    'img.scdn.io',
    'cloudflarecnimg.scdn.io',
    'cloudflareimg.cdn.sn',
    'edgeoneimg.cdn.sn',
])

# ============ 📤 上传接口 ============

@router.post("/oss/presign")
async def upload_image(file: UploadFile = File(...)):
    """上传图片到免费图床（带 DNS 容错 + IPv4 优先）"""
    
    # 同步的 requests 调用放在线程池，避免阻塞 FastAPI 事件循环
    def _do_upload():
        try:
            file_bytes = file.file.read()  # 注意：在线程中读，避免 async 混用
            file_name = file.filename or "upload"
            
            files = {
                'image': (file_name, file_bytes, file.content_type or 'application/octet-stream')
            }
            # 🔥 使用备用域名（解析更稳定），同时保留原始域名兜底
            cdn_domain = "cloudflarecnimg.scdn.io"
            api_domain = "img.scdn.io"  # API 接口域名（被补丁监控）
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept': 'application/json',
                'Referer': 'https://img.scdn.io/',
                'Host': api_domain,  # 显式指定 Host，双重保险
            }
            
            logger.info(f"📤 正在上传图片: {file_name} → {api_domain}")
            
            # 🔥 关键：URL 仍用原始域名，确保 SNI 和证书验证正常
            response = requests.post(
                f"https://{api_domain}/api/v1.php",
                files=files,
                data={'cdn_domain': cdn_domain},  # 返回的链接用这个域名
                headers=headers,
                timeout=30,
                verify=True  # ✅ 保持 SSL 验证，安全
            )
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.SSLError as e:
            logger.error(f"🔐 SSL 证书验证失败: {e}")
            raise
        except requests.exceptions.ConnectionError as e:
            logger.error(f"🔌 连接失败（网络/DNS）: {e}")
            raise
        except requests.exceptions.Timeout:
            logger.error("⏱️ 请求超时")
            raise
        except requests.exceptions.RequestException as e:
            logger.error(f"🌐 请求异常: {e}")
            raise

    try:
        # 🔥 异步接口中调用同步 requests，必须放到线程池
        result = await asyncio.to_thread(_do_upload)
        
        logger.info(f"✅ 图床返回: {result}")
        
        # 兼容不同返回格式
        uploaded_url = (
            result.get('url') or 
            result.get('data', {}).get('url') or
            result.get('link')
        )
        
        if not uploaded_url:
            raise HTTPException(
                status_code=500, 
                detail=f"图片上传失败，图床未返回有效 URL: {result}"
            )
            
        return {
            "uploadUrl": uploaded_url,
            "contentType": file.content_type,
            "accessUrl": uploaded_url
        }
        
    except HTTPException:
        # FastAPI 异常直接抛出
        raise
    except requests.exceptions.SSLError as e:
        logger.error(f"🔐 SSL 错误: {e}")
        raise HTTPException(status_code=502, detail="图床服务证书验证失败")
    except requests.exceptions.ConnectionError as e:
        logger.error(f"🔌 连接错误: {e}")
        raise HTTPException(status_code=502, detail="无法连接图床服务，请检查网络")
    except requests.exceptions.Timeout:
        logger.error("⏱️ 请求超时")
        raise HTTPException(status_code=504, detail="图床服务响应超时")
    except Exception as e:
        logger.error(f"💥 未知异常: {type(e).__name__} - {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"上传失败: {str(e)}")