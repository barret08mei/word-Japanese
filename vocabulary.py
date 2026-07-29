"""Vocabulary and answer normalization for Minna no Nihongo I, 2nd ed., lesson 14."""

from __future__ import annotations

import unicodedata


VOCABULARY = [
    {"id": "tsukemasu", "term": "つけます（Ⅱ）", "reading": "つけます", "answers": ["打开", "开启", "开", "开灯"]},
    {"id": "keshimasu", "term": "消します（Ⅰ）", "reading": "けします", "answers": ["关掉", "关闭", "关", "关灯"]},
    {"id": "akemasu", "term": "開けます（Ⅱ）", "reading": "あけます", "answers": ["打开", "开启", "开", "开门"]},
    {"id": "shimemasu", "term": "閉めます（Ⅱ）", "reading": "しめます", "answers": ["关闭", "关上", "关", "关门"]},
    {"id": "isogimasu", "term": "急ぎます（Ⅰ）", "reading": "いそぎます", "answers": ["赶快", "赶紧", "着急", "赶"]},
    {"id": "machimasu", "term": "待ちます（Ⅰ）", "reading": "まちます", "answers": ["等待", "等", "等候"]},
    {"id": "mochimasu", "term": "持ちます（Ⅰ）", "reading": "もちます", "answers": ["拿", "携带", "持有", "拿着"]},
    {"id": "torimasu", "term": "取ります（Ⅰ）", "reading": "とります", "answers": ["拿", "取", "拿取", "递"]},
    {"id": "tetsudaimasu", "term": "手伝います（Ⅰ）", "reading": "てつだいます", "answers": ["帮忙", "帮助", "帮"]},
    {"id": "yobimasu", "term": "呼びます（Ⅰ）", "reading": "よびます", "answers": ["叫", "呼叫", "叫来", "呼唤"]},
    {"id": "hanashimasu", "term": "話します（Ⅰ）", "reading": "はなします", "answers": ["说", "讲话", "说话", "交谈"]},
    {"id": "tsukaimasu", "term": "使います（Ⅰ）", "reading": "つかいます", "answers": ["使用", "用"]},
    {"id": "tomemasu", "term": "止めます（Ⅱ）", "reading": "とめます", "answers": ["停止", "停", "停放", "停车"]},
    {"id": "misemasu", "term": "見せます（Ⅱ）", "reading": "みせます", "answers": ["给看", "给……看", "出示", "展示"]},
    {"id": "oshiemasu", "term": "教えます（Ⅱ）", "reading": "おしえます", "answers": ["告诉", "教", "告知"]},
    {"id": "suwarimasu", "term": "座ります（Ⅰ）", "reading": "すわります", "answers": ["坐", "坐下"]},
    {"id": "tachimasu", "term": "立ちます（Ⅰ）", "reading": "たちます", "answers": ["站", "站立", "站起来"]},
    {"id": "hairimasu", "term": "入ります（Ⅰ）", "reading": "はいります", "answers": ["进入", "进去", "进"]},
    {"id": "demasu", "term": "出ます（Ⅱ）", "reading": "でます", "answers": ["出去", "离开", "出来", "出"]},
    {"id": "furimasu", "term": "降ります（Ⅰ）", "reading": "ふります", "answers": ["下雨", "下", "下雨雪"]},
    {"id": "copy", "term": "コピーします（Ⅲ）", "reading": "コピーします", "answers": ["复印", "复制"]},
    {"id": "denki", "term": "電気", "reading": "でんき", "answers": ["电", "电气", "电灯"]},
    {"id": "aircon", "term": "エアコン", "reading": "エアコン", "answers": ["空调", "空调器"]},
    {"id": "passport", "term": "パスポート", "reading": "パスポート", "answers": ["护照"]},
    {"id": "namae", "term": "名前", "reading": "なまえ", "answers": ["名字", "姓名", "名称"]},
    {"id": "juusho", "term": "住所", "reading": "じゅうしょ", "answers": ["地址", "住址"]},
    {"id": "chizu", "term": "地図", "reading": "ちず", "answers": ["地图"]},
    {"id": "shio", "term": "塩", "reading": "しお", "answers": ["盐", "食盐"]},
    {"id": "satou", "term": "砂糖", "reading": "さとう", "answers": ["糖", "砂糖", "白糖"]},
    {"id": "mondai", "term": "問題", "reading": "もんだい", "answers": ["问题", "题目", "题"]},
    {"id": "kotae", "term": "答え", "reading": "こたえ", "answers": ["答案", "回答"]},
    {"id": "yomikata", "term": "読み方", "reading": "よみかた", "answers": ["读法", "念法", "阅读方法"]},
    {"id": "kata", "term": "～方", "reading": "～かた", "answers": ["方法", "的方式", "的方法"]},
    {"id": "massugu", "term": "まっすぐ", "reading": "まっすぐ", "answers": ["一直", "笔直", "径直", "直走"]},
    {"id": "yukkuri", "term": "ゆっくり", "reading": "ゆっくり", "answers": ["慢慢地", "慢慢", "悠闲地", "好好地"]},
    {"id": "sugu", "term": "すぐ", "reading": "すぐ", "answers": ["马上", "立即", "立刻"]},
    {"id": "mata", "term": "また", "reading": "また", "answers": ["再", "又", "再次"]},
    {"id": "atode", "term": "後で", "reading": "あとで", "answers": ["稍后", "以后", "待会儿", "之后"]},
    {"id": "mousukoshi", "term": "もう少し", "reading": "もうすこし", "answers": ["再一点", "再稍微", "再一点点"]},
    {"id": "mou", "term": "もう～", "reading": "もう～", "answers": ["再", "另外", "再一个"]},
    {"id": "iidesuyo", "term": "いいですよ", "reading": "いいですよ", "answers": ["可以呀", "好啊", "可以", "没问题"]},
    {"id": "saa", "term": "さあ", "reading": "さあ", "answers": ["来吧", "那么", "好啦"]},
    {"id": "are", "term": "あれ？", "reading": "あれ", "answers": ["咦", "哎呀", "奇怪"]},
    {
        "id": "turn-right",
        "term": "信号を右へ曲がってください",
        "reading": "しんごうを みぎへ まがってください",
        "answers": ["请在红绿灯处右转", "在红绿灯处右转", "请在信号灯处右转", "红绿灯右转"],
    },
    {
        "id": "korede",
        "term": "これでお願いします",
        "reading": "これで おねがいします",
        "answers": ["请收这个", "就用这个付款", "用这个付款", "就这个吧", "麻烦用这个"],
    },
    {"id": "otsuri", "term": "お釣り", "reading": "おつり", "answers": ["找零", "零钱", "找的钱"]},
    {"id": "midorichou", "term": "みどり町", "reading": "みどりちょう", "answers": ["绿町", "绿町地名"]},
]


_PUNCTUATION = str.maketrans("", "", "，。！？、；：,.!?;:（）()【】[]“”\"'…·")


def normalize_answer(value: str) -> str:
    """Normalize harmless Chinese typography differences without guessing meaning."""
    normalized = unicodedata.normalize("NFKC", value).lower().translate(_PUNCTUATION)
    return "".join(normalized.split())
