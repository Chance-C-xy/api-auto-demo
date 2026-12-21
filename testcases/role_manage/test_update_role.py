import time
from typing import Any
import yaml
import pytest
from common.request_util import send_request
import allure

with open("data/role_manage/update_role.yaml", encoding="utf-8") as f:
    cases = yaml.safe_load(f)


@allure.feature("角色管理")
@allure.story("修改角色")
@pytest.mark.parametrize("case", cases, ids=[c["case_id"] for c in cases])
def test_update_role(case: Any, auth_headers: dict[str, str], create_role: dict[str, Any]):
    ts = str(int(time.time() * 1000))
    body = {**case.get("body",{}),
        "name": f"auto_role_{ts}",
        "key": f"auto_role_key_{ts}",
        "sort": 3,
        "status": create_role["status"],
        "id": create_role["id"],
        "modifier_name": create_role["modifier_name"],
        "creator_name": create_role["creator_name"],
        "create_datetime": create_role["create_datetime"],
        "update_datetime": create_role["update_datetime"],
        "users": [],
        "description": create_role["description"],
        "modifier": create_role["modifier"],
        "dept_belong_id": create_role["dept_belong_id"],
        "creator": create_role["creator"]
    }
    headers=case.get("headers", {})
    if case.get("need_auth", True):
    # 用的是 .get()，没写这个键时默认返回 True，不会报错。你现在的正向用例 YAML 里大概率没写 need_auth，直接改中括号就会挂。
        headers = {**case.get("headers", {}), **auth_headers}
    # params={"page": 1, "limit": 20, "name": create_role["name"]}
    # params = {**case.get("params", {}), "name": create_role["name"]}
    url = f"/api/system/role/{create_role['id']}/"
    print(url)
    resp = send_request(
        "PUT", 
        url = url,
        headers=headers,
        json_data=body
    )
    #采用按类型分别断言的方法
    expected = case["expected"]
    assert resp.status_code == expected["status_code"]
    result = resp.json()
    print(result)
    assert result["code"] == expected["code"]
    
    exp_msg = expected["msg"]
    if isinstance(exp_msg, dict):
    # isinstance(对象, 类型) 是 Python 的内置函数，用来判断一个变量是不是某种数据类型。
    # 按期望字典里的每个 key 逐层对比
        for k, v in exp_msg.items():
            assert result["msg"][k] == v
    else:
        assert result["msg"] == exp_msg
    