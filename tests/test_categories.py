from smartdesk.categories import normalize_category


def test_normalize_exact_match():
    assert normalize_category("工具") == "工具"


def test_normalize_alias():
    assert normalize_category("编程") == "工具"
    assert normalize_category("图片") == "文件"
    assert normalize_category("微信") == "其他"  # unknown -> 其他


def test_normalize_unknown():
    assert normalize_category("随便什么") == "其他"
