def evaluate(trace):
    # pytest を実行したツール呼び出しのうち、最後の 1 回を探す
    runs = 0
    last = None
    for span in trace.get("spans") or []:
        args = span.get("attributes.gen_ai.tool.call.arguments")
        if "-m pytest" not in str(args or ""):
            continue
        runs += 1
        start = span.get("start_time_unix_nano")
        if last is None or start > last.get("start_time_unix_nano"):
            last = span
    if last is None:
        return {"metrics": [{
            "name": "last_pytest", "verdict": "bad",
            "reason": "pytest を実行していません"}]}

    # 最後の 1 回の結果で判定する
    res = last.get("attributes.gen_ai.tool.call.result")
    result = str(res or "")
    evidence = {"runs": runs, "result": result[-200:]}
    passed = " passed" in result and " failed" not in result
    if passed and last.get("status_code") != 2:
        return {"metrics": [{
            "name": "last_pytest", "verdict": "good",
            "reason": "最後の pytest は成功しました",
            "evidence": evidence}]}
    return {"metrics": [{
        "name": "last_pytest", "verdict": "bad",
        "reason": "最後の pytest が成功していません",
        "evidence": evidence}]}
