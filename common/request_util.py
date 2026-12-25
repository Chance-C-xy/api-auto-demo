# common/request_util.py
import requests
import allure
from common.logger import logger
import time
import os
# BASE_URL = "http://127.0.0.1:8000"
BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

def send_request(method, url, headers=None, params=None, json_data=None, data=None, **kwargs):
    full_url = BASE_URL + url
    start = time.time()

    logger.info(f"请求开始: {method.upper()} {full_url}")
    if params:
        logger.info(f"params: {params}")
    if json_data:
        logger.info(f"json: {json_data}")
    if data:
        logger.info(f"data: {data}")

    try:
        response = requests.request(
            method=method.upper(),
            url=full_url,
            headers=headers,
            json=json_data,
            data=data,
            timeout=10,
            **kwargs
        )
    except Exception as e:
        logger.error(f"请求异常: {method.upper()} {full_url} | {e}")
        raise

    cost = int((time.time() - start) * 1000)
    # 响应体太长时截断，避免日志爆掉
    resp_text = response.text[:500] if response.text else ""
    logger.info(f"请求结束: {method.upper()} {full_url} | 状态码: {response.status_code} | 耗时: {cost}ms")
    logger.info(f"响应片段: {resp_text}")

    allure.attach(
        f"{method.upper()} {full_url}\nparams={params}\njson={json_data}",
        name="Request",
        attachment_type=allure.attachment_type.TEXT
    )
    allure.attach(
        response.text,
        name="Response",
        attachment_type=allure.attachment_type.TEXT
    )
    return response