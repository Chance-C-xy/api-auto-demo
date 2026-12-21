from typing import Any

import pytest
import time
from common.request_util import send_request

@pytest.fixture(scope="session")
def access_token():
    """
        获取 access_token
    Returns:
        _type_: _description_
    """
    resp = send_request(
        "POST",
        "/api/login/",
        headers={"Content-Type": "application/json"},
        json_data={
            "username": "superadmin",
            "password": "a66abb5684c45962d887564f08346e8d",
            "captcha": ""
        }
    )
    return resp.json()["data"]["access"]

@pytest.fixture(scope="session")
def auth_headers(access_token: Any):
    """
        获取标准格式请求头认证
    Args:
        access_token (_type_): _description_

    Returns:
        _type_: _description_
    """
    return {"Authorization": f"JWT {access_token}"}

@pytest.fixture(scope="session")
def create_role(auth_headers: dict[str, str]):
    """_summary_
        用户角色增删改查前置造数-获取角色id、角色名称、角色权限标识
    Args:
        auth_headers (_type_): _description_

    Yields:
        _type_: _description_
    """
    ts = str(int(time.time() * 1000))
    body = {
        "name": f"auto_role_{ts}",
        "key": f"auto_role_key_{ts}",
        "status": True,
        "sort": 1
    }
    resp = send_request(
        "POST", "/api/system/role/",
        headers={"Content-Type": "application/json", **auth_headers},
        json_data=body
    )
    result = resp.json()
    assert result["code"] == 2000, f"前置创建角色失败: {result}"
    # 如果新增接口没成功，后面依赖它的查询、修改、删除用例跑起来就会因为“角色不存在”报一堆莫名其妙的错，
    # 你根本分不清是业务接口坏了，还是前置造数就失败了。
    # 在 fixture 里断言，本质是快速失败（fail fast）+ 明确报错位置。
    role_id = result["data"]["id"]
    role_name = result["data"]["name"]
    role_key = result["data"]["key"]
    role_modifier_name = result["data"]["modifier_name"]
    role_creator_name = result["data"]["creator_name"]
    role_create_datetime = result["data"]["create_datetime"]
    role_update_datetime = result["data"]["update_datetime"]
    role_description = result["data"]["description"]
    role_modifier = result["data"]["modifier"]
    role_dept_belong_id = result["data"]["dept_belong_id"]
    role_creator = result["data"]["creator"]
    role_sort = result["data"]["sort"]
    role_status = result["data"]["status"]
    yield {
        "id": role_id, 
        "name": role_name, 
        "status": role_status,
        "key": role_key, 
        "sort": role_sort,
        "modifier_name": role_modifier_name, 
        "creator_name": role_creator_name,
        "create_datetime": role_create_datetime,
        "update_datetime": role_update_datetime,
        "description": role_description,
        "modifier": role_modifier,
        "dept_belong_id": role_dept_belong_id,
        "creator": role_creator
        }

    # teardown：用例结束后删除，避免数据堆积
    send_request("DELETE", f"/api/system/role/{role_id}/", headers=auth_headers)

@pytest.fixture(scope="session")
def role_to_delete(auth_headers: dict[str, str]):
    """_summary_
        用户角色删除的前置造数-获取角色id、角色名称、角色权限标识，并且无后置清理数据操作
    Args:
        auth_headers (_type_): _description_

    Yields:
        _type_: _description_
    """
    ts = str(int(time.time() * 1000))
    body = {
        "name": f"auto_role_{ts}",
        "key": f"auto_role_key_{ts}",
        "status": True,
        "sort": 1
    }
    resp = send_request(
        "POST", "/api/system/role/",
        headers={"Content-Type": "application/json", **auth_headers},
        json_data=body
    )
    result = resp.json()
    assert result["code"] == 2000, f"前置创建角色失败: {result}"
    # 如果新增接口没成功，后面依赖它的查询、修改、删除用例跑起来就会因为“角色不存在”报一堆莫名其妙的错，
    # 你根本分不清是业务接口坏了，还是前置造数就失败了。
    # 在 fixture 里断言，本质是快速失败（fail fast）+ 明确报错位置。
    role_id = result["data"]["id"]
    role_name = result["data"]["name"]
    role_key = result["data"]["key"]
    role_modifier_name = result["data"]["modifier_name"]
    role_creator_name = result["data"]["creator_name"]
    role_create_datetime = result["data"]["create_datetime"]
    role_update_datetime = result["data"]["update_datetime"]
    role_description = result["data"]["description"]
    role_modifier = result["data"]["modifier"]
    role_dept_belong_id = result["data"]["dept_belong_id"]
    role_creator = result["data"]["creator"]
    role_sort = result["data"]["sort"]
    role_status = result["data"]["status"]
    yield {
        "id": role_id, 
        "name": role_name, 
        "status": role_status,
        "key": role_key, 
        "sort": role_sort,
        "modifier_name": role_modifier_name, 
        "creator_name": role_creator_name,
        "create_datetime": role_create_datetime,
        "update_datetime": role_update_datetime,
        "description": role_description,
        "modifier": role_modifier,
        "dept_belong_id": role_dept_belong_id,
        "creator": role_creator
        }