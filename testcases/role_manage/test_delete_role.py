import time
from typing import Any
import yaml
import pytest
from common.request_util import send_request
import allure

with open("data/role_manage/delete_role.yaml", encoding="utf-8") as f:
    cases = yaml.safe_load(f)


@allure.feature("角色管理")
@allure.story("删除角色")
@pytest.mark.parametrize("case", cases, ids=[c["case_id"] for c in cases])
def test_delete_role(case: Any, auth_headers: dict[str, str], role_to_delete: dict[str, Any]):
    ts = str(int(time.time() * 1000))
    body = {**case.get("body",{}),
        "id": role_to_delete["id"]
    }
    headers=case.get("headers", {})
    if case.get("need_auth", True):
    # 用的是 .get()，没写这个键时默认返回 True，不会报错。你现在的正向用例 YAML 里大概率没写 need_auth，直接改中括号就会挂。
        headers = {**case.get("headers", {}), **auth_headers}
    # params={"page": 1, "limit": 20, "name": role_to_delete["name"]}
    # params = {**case.get("params", {}), "name": role_to_delete["name"]}
    url = f"/api/system/role/{role_to_delete['id']}/"
    method = case.get("method")
    print(url)
    resp = send_request(
        method=method,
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
    