from flask import Flask, render_template, jsonify
import requests
import random

app = Flask(__name__)

# 서울 열린데이터 API
SEOUL_API_KEY = "4a4550595263687937347a6949636a"

# 초성 리스트
chosung_list = [
    "ㄱ","ㄴ","ㄷ","ㄹ","ㅁ",
    "ㅂ","ㅅ","ㅇ","ㅈ","ㅊ",
    "ㅋ","ㅌ","ㅍ","ㅎ"
]


# 한글 초성 추출
def get_chosung(text):

    result = []

    for char in text:

        if '가' <= char <= '힣':

            code = ord(char) - ord('가')
            cho = code // 588

            cho_list = [
                "ㄱ","ㄲ","ㄴ","ㄷ","ㄸ",
                "ㄹ","ㅁ","ㅂ","ㅃ","ㅅ",
                "ㅆ","ㅇ","ㅈ","ㅉ","ㅊ",
                "ㅋ","ㅌ","ㅍ","ㅎ"
            ]

            if cho < len(cho_list):
                result.append(cho_list[cho])

    return result


# 서울 지하철역 가져오기
def get_stations():

    url = f"http://openapi.seoul.go.kr:8088/{SEOUL_API_KEY}/json/SearchSTNBySubwayLineInfo/1/1000/"

    res = requests.get(url)

    if res.status_code != 200:
        print("API 연결 실패")
        return []

    try:
        data = res.json()
    except:
        print("JSON 변환 실패")
        print(res.text)
        return []

    if "SearchSTNBySubwayLineInfo" not in data:
        print("API 데이터 없음")
        return []

    rows = data["SearchSTNBySubwayLineInfo"]["row"]

    stations = []

    for r in rows:
        name = r["STATION_NM"]
        stations.append(name)

    # 중복 제거
    stations = list(set(stations))

    return stations


# 메인 페이지
@app.route("/")
def home():
    return render_template("index.html")


# 룰렛 실행
@app.route("/spin")
def spin():

    # 초성 두 개 랜덤
    cho1 = random.choice(chosung_list)
    cho2 = random.choice(chosung_list)

    stations = get_stations()

    result = []

    for s in stations:

        cho = get_chosung(s)

        if cho1 in cho and cho2 in cho:
            result.append(s)

    result = result[:10]

    return jsonify({
        "cho1": cho1,
        "cho2": cho2,
        "stations": result
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)