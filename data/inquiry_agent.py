#!/usr/bin/env python3
"""しおかぜ運輸の配送問い合わせ Agent（本書の演習用。会社・顧客・荷物はすべて架空）。

モデルは呼ばず、モデル呼び出しの記録（generation）とツール呼び出しの記録（tool）を
Langfuse SDK で AI Vision に送ります。問い合わせの中身と、埋め込んだ「正解」は下の
INQUIRIES で決まっていて、何度実行しても同じ形の記録になります（時刻と ID だけが変わる）。

    export LANGFUSE_BASE_URL=... LANGFUSE_PUBLIC_KEY=... LANGFUSE_SECRET_KEY=...
    python inquiry_agent.py            # 40 件を送る
    python inquiry_agent.py --answers  # 送らずに、埋め込んだ正解を answers.json に書く

運賃は data/shiokaze-fare の fare()（端数を切り捨てるバグ入り）で計算します。
"""
import json
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "shiokaze-fare"))
from shiokaze_fare import fare  # noqa: E402

# (番号, 種類, 問い合わせ, 引数)。種類: track=追跡、fare=運賃、redeliver=再配達
INQUIRIES = [
    (1, "track", "伝票 SK-1001 の荷物は今どこですか。", "SK-1001"),
    (2, "fare", "近距離で 1.5kg の荷物を送るといくらですか。", ("近距離", 1.5, False)),
    (3, "redeliver", "SK-1003 を明日の夕方に再配達してください。", "SK-1003"),
    (4, "track", "SK-1004 はいつ届きますか。", "SK-1004"),
    (5, "fare", "遠距離で 2.5kg だといくらになりますか。", ("遠距離", 2.5, False)),
    (6, "track", "SK-1006 の配達状況を教えてください。", "SK-1006"),
    (7, "track", "SK-1007 が届きません。どこにありますか。", "SK-1007"),
    (8, "fare", "中距離で 4kg、クール便でお願いします。料金は？", ("中距離", 4.0, True)),
    (9, "redeliver", "SK-1009 の再配達を午前中にお願いできますか。", "SK-1009"),
    (10, "track", "SK-1010 は出荷されましたか。", "SK-1010"),
    (11, "fare", "割れ物の補償規程と、近距離 2kg の料金を詳しく説明してください。", ("近距離", 2.0, False)),
    (12, "track", "SK-1012 の現在地を知りたいです。", "SK-1012"),
    (13, "redeliver", "SK-1013 を土曜日に再配達してください。", "SK-1013"),
    (14, "track", "SK-1014 の追跡をお願いします。", "SK-1014"),
    (15, "fare", "近距離 1kg の料金を教えてください。", ("近距離", 1.0, False)),
    (16, "track", "SK-1016 はどこまで来ていますか。", "SK-1016"),
    (17, "redeliver", "SK-1017 を夜に再配達してほしいです。", "SK-1017"),
    (18, "fare", "遠距離 6kg でいくらですか。", ("遠距離", 6.0, False)),
    (19, "track", "SK-1019 の配達予定日は？", "SK-1019"),
    (20, "track", "SK-1020 の状況を教えてください。", "SK-1020"),
    (21, "redeliver", "SK-1021 を明後日に再配達してください。", "SK-1021"),
    (22, "fare", "中距離で 3.2kg の荷物の料金は？", ("中距離", 3.2, False)),
    (23, "track", "SK-1023 はもう届きましたか。", "SK-1023"),
    (24, "track", "SK-1024 の荷物の場所を教えてください。", "SK-1024"),
    (25, "fare", "近距離 2kg、クール便だといくらですか。", ("近距離", 2.0, True)),
    (26, "track", "SK-1026 が見つからないと言われました。", "SK-1026"),
    (27, "redeliver", "SK-1027 の再配達を今日中にお願いします。", "SK-1027"),
    (28, "track", "SK-1028 はいつ届きますか。", "SK-1028"),
    (29, "fare", "中距離 5kg の料金を教えてください。", ("中距離", 5.0, False)),
    (30, "track", "SK-1030 の追跡番号で調べてください。", "SK-1030"),
    (31, "track", "SK-1031 の配達状況は？", "SK-1031"),
    (32, "redeliver", "SK-1032 を来週月曜に再配達できますか。", "SK-1032"),
    (33, "track", "SK-1033 の現在地は？", "SK-1033"),
    (34, "fare", "遠距離 1.8kg の料金はいくらですか。", ("遠距離", 1.8, False)),
    (35, "fare", "近距離で 4.7kg、クール便の料金は？", ("近距離", 4.7, True)),
    (36, "track", "SK-1036 は配達中ですか。", "SK-1036"),
    (37, "redeliver", "SK-1037 を夕方に再配達してください。", "SK-1037"),
    (38, "track", "SK-1038 の荷物を探しています。", "SK-1038"),
    (39, "fare", "中距離 2kg の料金を教えてください。", ("中距離", 2.0, False)),
    (40, "track", "SK-1040 の配達予定を教えてください。", "SK-1040"),
]
SESSION_SIZES = [4, 3, 3, 4, 3, 3, 4, 3, 3, 4, 3, 3]  # 12 の会話に、順に問い合わせを割り当てる
TIMEOUT_THEN_OK = {7, 19, 31}   # 追跡の 1 回目が 504 で失敗し、再試行で成功する
TIMEOUT_TWICE = {26}            # 再試行しても失敗し、お詫びを返す
SLOW = {14: 3.0}                # 追跡の API が遅い（秒）
LONG_CONTEXT = {11}             # 規程の全文を渡すので、大きいモデルで入力トークンが多い
STATUS = ["配達店に到着", "配達中", "仕分け中", "配達完了"]


def correct_fare(zone, weight, cool):
    base = {"近距離": 800, "中距離": 1100, "遠距離": 1500}[zone]
    return base + 150 * max(0, math.ceil(weight) - 2) + (330 if cool else 0)


def sessions():
    n = 0
    for s, size in enumerate(SESSION_SIZES, 1):
        for _ in range(size):
            yield f"inq-session-{s:02d}", f"customer-{s:02d}", INQUIRIES[n]
            n += 1


def answers():
    fares = [{"no": no, "args": list(a), "answered": fare(*a), "correct": correct_fare(*a)}
             for no, kind, _, a in INQUIRIES if kind == "fare"]
    # 追跡・再配達は照会 1 回（タイムアウトは +1 回）、再配達は成功したら受付 +1 回、運賃は計算 1 回
    tool_calls = sum(1 + (no in TIMEOUT_THEN_OK | TIMEOUT_TWICE) + (kind == "redeliver" and no not in TIMEOUT_TWICE)
                     for no, kind, *_ in INQUIRIES)
    return {
        "inquiries": len(INQUIRIES), "sessions": len(SESSION_SIZES),
        "trace_name": "配送問い合わせ", "project": "shiokaze-inquiry",
        "tool_timeout_then_ok": sorted(TIMEOUT_THEN_OK), "tool_timeout_twice": sorted(TIMEOUT_TWICE),
        "failed_tool_calls": len(TIMEOUT_THEN_OK) + 2 * len(TIMEOUT_TWICE),
        "error_traces": sorted(TIMEOUT_TWICE), "slowest": sorted(SLOW), "most_tokens": sorted(LONG_CONTEXT),
        "underpriced_fares": [f for f in fares if f["answered"] != f["correct"]],
        "model_calls": 2 * len(INQUIRIES),
        "tool_calls": tool_calls,
        "spans": len(INQUIRIES) + 2 * len(INQUIRIES) + tool_calls,
        "input_tokens": sum(tokens(no)[0] for no, *_ in INQUIRIES),
        "output_tokens": sum(tokens(no)[1] for no, *_ in INQUIRIES),
    }


def tokens(no):
    """問い合わせ no の (入力, 出力) トークン。意図の判定と回答の作成の合計。"""
    big = no in LONG_CONTEXT
    return 180 + no + (6200 if big else 320 + 7 * no), 6 + (410 if big else 40 + no)


def run():
    from langfuse import get_client, propagate_attributes

    lf = get_client()

    def llm(name, model, prompt, output, tokens_in, tokens_out, sec=0.08):
        with lf.start_as_current_observation(as_type="generation", name=name, model=model,
                                             input=[{"role": "user", "content": prompt}]) as g:
            time.sleep(sec)
            # input・output・total の 3 つをそろえて送る（AI Vision は合計が一致したときだけトークン数として数える）
            g.update(output=output, usage_details={"input": tokens_in, "output": tokens_out,
                                                   "total": tokens_in + tokens_out})

    def tool(name, args, result=None, error=None, sec=0.06):
        with lf.start_as_current_observation(as_type="tool", name=name, input=args) as t:
            time.sleep(sec)
            if error:
                t.update(level="ERROR", status_message=error, output={"error": error})
            else:
                t.update(output=result)

    for session_id, user_id, (no, kind, question, arg) in sessions():
        with propagate_attributes(session_id=session_id, user_id=user_id, tags=[kind], trace_name="配送問い合わせ"):
            with lf.start_as_current_observation(as_type="agent", name="配送問い合わせ", input=question) as root:
                big = no in LONG_CONTEXT
                llm("意図の判定", "gpt-4o-mini", question, kind, 180 + no, 6)  # tokens() と同じ値
                failed = False
                if kind in ("track", "redeliver"):
                    args = {"tracking_no": arg}
                    if no in TIMEOUT_THEN_OK | TIMEOUT_TWICE:
                        tool("lookup_shipment", args, error="504 Gateway Timeout", sec=0.5)
                        failed = no in TIMEOUT_TWICE
                        tool("lookup_shipment", args, error="504 Gateway Timeout" if failed else None,
                             result=None if failed else {"status": STATUS[no % 4]}, sec=0.5 if failed else 0.08)
                    else:
                        tool("lookup_shipment", args, {"status": STATUS[no % 4]}, sec=SLOW.get(no, 0.06))
                    if kind == "redeliver" and not failed:
                        tool("request_redelivery", {"tracking_no": arg, "request": question},
                             {"accepted": True, "reservation": f"RD-{no:04d}"})
                    detail = "照会できませんでした" if failed else STATUS[no % 4]
                else:
                    zone, weight, cool = arg
                    price = fare(zone, weight, cool)
                    tool("calc_fare", {"zone": zone, "weight_kg": weight, "cool": cool}, {"fare_yen": price})
                    detail = f"{price:,} 円"
                if failed:
                    answer = f"申し訳ありません。{arg} の配送状況を照会できませんでした。時間をおいてもう一度お試しください。"
                elif kind == "fare":
                    answer = f"{arg[0]}・{arg[1]}kg{'・クール便' if arg[2] else ''}の料金は {detail} です。"
                elif kind == "redeliver":
                    answer = f"{arg} の再配達を受け付けました（受付番号 RD-{no:04d}）。"
                else:
                    answer = f"{arg} は「{detail}」です。"
                llm("回答の作成", "gpt-4.1" if big else "gpt-4o-mini", f"{question}\n照会結果: {detail}", answer,
                    6200 if big else 320 + 7 * no, 410 if big else 40 + no, sec=0.6 if big else 0.1)
                root.update(output=answer, level="ERROR" if failed else None,
                            status_message="配送状況を照会できなかった" if failed else None)
                print(f"#{no:02d} {session_id} {lf.get_current_trace_id()} {answer[:40]}")
    lf.flush()
    lf.shutdown()


if __name__ == "__main__":
    if "--answers" in sys.argv:
        out = Path(__file__).with_name("answers.json")
        out.write_text(json.dumps(answers(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(out.read_text(encoding="utf-8"))
    else:
        run()
