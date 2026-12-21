import yaml
import pytest
from common.request_util import send_request
import allure

with open("data/user_info/user_info.yaml", encoding="utf-8") as f:
    user_info_cases = yaml.safe_load(f)


@allure.feature("用户信息")
@allure.story("查询用户信息")
@pytest.mark.parametrize("case", user_info_cases, ids=[c["case_id"] for c in user_info_cases])
def test_user_info(case, auth_headers):
    headers=case.get("headers", {})
    if case.get("need_auth", True):
        # 用的是 .get()，没写这个键时默认返回 True，不会报错。你现在的正向用例 YAML 里大概率没写 need_auth，直接改中括号就会挂。
        headers = {**case.get("headers", {}), **auth_headers}
    resp = send_request(
        method=case["method"],
        url=case["url"],
        headers=headers,
        json_data=case.get("body"),
    )
    # assert resp.status_code == case["expected"]["status_code"]
    # result = resp.json()
    # assert result["code"] == case["expected"]["code"]
    # assert result["msg"] == case["expected"]["msg"]

    #采用按类型分别断言的方法
    expected = case["expected"]
    assert resp.status_code == expected["status_code"]
    result = resp.json()
    assert result["code"] == expected["code"]

    exp_msg = expected["msg"]
    if isinstance(exp_msg, dict):
    # isinstance(对象, 类型) 是 Python 的内置函数，用来判断一个变量是不是某种数据类型。
    # 按期望字典里的每个 key 逐层对比
        for k, v in exp_msg.items():
            assert result["msg"][k] == v
    else:
        assert result["msg"] == exp_msg

# def test_user_info_without_auth():
#     """不带 Authorization 头"""
#     resp = send_request("GET", "/api/system/user/user_info/")
#     result = resp.json()
#     assert result["code"] == 4000
#     assert result["msg"] == "身份认证信息未提供。"

# def test_user_info_invalid_token():
#     """携带非法 token"""
#     headers = {"Authorization": "JWT invalid_token_123"}
#     resp = send_request("GET", "/api/system/user/user_info/", headers=headers)
#     result = resp.json()
#     assert result["code"] == 401
#     assert result["msg"]["code"] == "token_not_valid"
#     # 这里的 msg 以你实际接口返回为准，比如“认证失败”或“token无效”

# def test_user_info_wrong_prefix():
#     """用 Bearer 代替 JWT，验证服务端前缀校验"""
#     resp = send_request(
#         "GET",
#         "/api/system/user/user_info/",
#         headers={"Authorization": "Bearer fake_token"}
#     )
#     result = resp.json()
#     assert result["code"] == 4000
#     assert result["msg"] == "身份认证信息未提供。"

