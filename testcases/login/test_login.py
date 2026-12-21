from typing import Any

import yaml
import pytest
from common.request_util import send_request
import allure

with open("data/login/login.yaml", encoding="utf-8") as f:
    login_cases = yaml.safe_load(f)

# @allure.feature("登录模块")
# @allure.story("登录")
@pytest.mark.parametrize("case", login_cases, ids=[c["case_id"] for c in login_cases])
def test_login(case: Any):
    allure.dynamic.feature(case.get("module"))
    allure.dynamic.story(case.get("story"))
    resp = send_request(
        method=case["method"],
        url=case["url"],
        headers=case.get("headers"),
        json_data=case.get("body"),
    )
    assert resp.status_code == case["expected"]["status_code"]
    result = resp.json()
    assert result["code"] == case["expected"]["code"]
    assert result["msg"] == case["expected"]["msg"]

# def test_fixture_token(access_token):
#     print(access_token)
#     assert access_token is not None
#     assert len(access_token) > 20