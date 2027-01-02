<div align="center">

<img src="../../docs/sidepad.png" width="112" alt="SidePad">

# SidePad

**iPad에 쓰고, ChatGPT에 바로 물어보세요.**

</div>

![왼쪽 ChatGPT의 기댓값 문제와 오른쪽 SidePad에 보이는 iPad 계산기와 Goodnotes 손풀이](../../docs/sidepad-study.png)

*왼쪽은 ChatGPT가 낸 기댓값 문제, 오른쪽은 SidePad로 띄운 iPad 계산기와 Goodnotes 풀이입니다.*

SidePad는 **iPad 화면을 Windows, Linux, macOS에서 ChatGPT Work 대화 옆에 실시간으로 띄워 주는 스킬**입니다. 필기를 캡처하고 대화창에 붙여 넣는 과정을 매번 반복할 필요가 없어요.

문제를 풀다가 막히면 **“여기서 처음 틀린 줄만 찾아줘”**라고 물어보세요. iPad에서 식을 고치고 **“이제 맞아?”**라고 이어서 질문하면 ChatGPT가 그때의 화면을 다시 확인합니다.

## 무엇을 보여 줄 수 있나요?

| iPad에서 | ChatGPT에 이렇게 물어보세요 |
| --- | --- |
| Goodnotes에 적은 풀이 | “정답은 말하지 말고 다음 단계로 갈 힌트 하나만 줘.” |
| 논문에 표시해 둔 그래프 | “동그라미 친 구간과 아래 문단이 어떻게 연결돼?” |
| 그림 앱에 나란히 놓은 시안 | “두 그림 중 시선이 주인공에게 먼저 가는 쪽은 어디야?” |
| 손으로 그린 도면 | “빨간 화살표를 따라갈 때 동선이 겹치는 곳을 찾아줘.” |

## 시작하기

[macOS](../../README.md#macos)와 [Linux](../../README.md#linux)에서는 각 운영체제의 설치 방법에 따라 수신기를 빌드하고 스킬을 등록하세요.

Windows PC에서 아래 내용을 복사해 **ChatGPT Work**에 보내세요.

```text
https://github.com/1st0Groom/SidePad/tree/main/skills/sidepad

이거 설치하고 실행해줘. 사용법도 알려줘.
```

처음 한 번은 ChatGPT가 SidePad를 설치하고 실행합니다. 오른쪽에 화면이 자동으로 열리지 않으면 실행 후 PC에서 [SidePad 화면 열기](http://127.0.0.1:18792/)를 누르세요.

PC와 iPad를 같은 공유기에 연결하고, iPad에서 **제어 센터 → 화면 미러링 → SidePad**를 선택하세요. 암호를 물어보면 PC에 뜬 네 자리 숫자를 입력하면 돼요.

화면이 보이면 **“필기 확인해 봐”**라고 물어보세요. 다음부터는 **“사이드패드 켜줘”**라고 한 뒤 iPad에서 미러링만 다시 연결하면 됩니다.

Windows 10/11 x64, Linux 또는 macOS와 로컬 스킬과 명령 실행 및 내장 브라우저를 지원하는 ChatGPT Work가 필요합니다. PC와 iPad는 같은 공유기에 연결하세요. iPad 앱 설치나 별도 API 키는 필요 없습니다.

> [!NOTE]
> Windows에서는 첫 실행 때 Windows용 수신기를 자동으로 내려받습니다. 코드 서명 전 테스트 빌드이므로 신뢰하는 개인 네트워크에서 사용하세요. 화면 확인을 요청하면 현재 보이는 내용이 AI 분석에 사용됩니다.

[더 많은 활용 예시와 자주 묻는 질문](../../README.md) · [스킬 내용](SKILL.md) · [Windows 다운로드](https://github.com/1st0Groom/SidePad/releases)
