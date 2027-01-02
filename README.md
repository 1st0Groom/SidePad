<div align="center">

<img src="docs/sidepad.png" width="112" alt="SidePad">

# SidePad

**iPad에 쓰고, ChatGPT에 바로 물어보세요.**

**Windows · macOS · Linux에서 사용할 수 있어요.**

[Windows 설치](#windows)　·　[Mac 설치](#macos)　·　[Linux 설치](#linux)

[활용 예시](#이렇게-활용해-보세요)　·　[스킬 열기](https://github.com/1st0Groom/SidePad/tree/main/skills/sidepad)

</div>

![왼쪽 ChatGPT의 기댓값 문제와 오른쪽 SidePad에 보이는 iPad 계산기와 Goodnotes 손풀이](docs/sidepad-study.png)

*왼쪽은 ChatGPT가 낸 기댓값 문제, 오른쪽은 SidePad로 띄운 iPad 계산기와 Goodnotes 풀이입니다.*

**“기댓값이 1,550원으로 나왔어. 내가 확률을 제대로 곱했는지 봐줘.”**

**SidePad**는 iPad 화면을 컴퓨터의 ChatGPT Work 대화 옆에 실시간으로 띄워 줍니다. 왼쪽에서 받은 문제를 오른쪽 Goodnotes에서 풀고, 그대로 질문하세요. ChatGPT가 요청한 시점의 화면을 보고 답합니다.

답변을 읽고, iPad에서 한 줄을 고치고, **“이제 맞아?”**라고 이어서 물어보세요. 새 이미지를 준비할 필요가 없습니다.

## 이런 분께 추천해요

- **손으로 풀어야 이해가 잘되는 분**　수식이나 도형을 키보드로 옮기지 않고, 막힌 부분에서 힌트를 받을 수 있어요.
- **PDF에 밑줄을 그으며 읽는 분**　문단과 그래프를 한 화면에 놓고, 두 내용이 어떻게 연결되는지 물어볼 수 있어요.
- **그려 가며 생각하는 분**　스케치나 설계도에 직접 화살표를 그려 질문할 위치를 짚을 수 있어요.

## 이렇게 활용해 보세요

### ✍️ 풀이를 고치면서 한 단계씩 확인하기

Goodnotes에 문제와 풀이를 함께 띄워 두세요. 먼저 힌트만 받고, 직접 고친 다음 다시 확인하면 풀이의 어느 단계에서 실수했는지 짚기 좋습니다.

> **나**　정답은 말하지 말고, 처음 틀린 줄만 찾아줘.
>
> **ChatGPT**　두 번째 줄을 볼까요? (x + 2)²을 (x + 2)(x + 2)로 풀어 쓰면 어떤 항들이 생기나요?
>
> *iPad에서 식을 다시 전개합니다.*
>
> **나**　가운데에 4x를 추가했어. 이번엔 맞아?

### 📖 논문의 그림과 본문을 함께 읽기

논문의 그래프와 설명 문단이 함께 보이도록 확대하고, 궁금한 구간에 동그라미를 그려 보세요.

> “동그라미 친 구간에서 파란 선과 회색 선이 벌어져. 아래 문단에서 이 차이를 어떻게 설명하는지 찾아줘. 화면만으로 알 수 없는 부분은 구분해 줘.”

### 🎨 스케치 두 개를 나란히 비교하기

그림 앱에서 시안을 나란히 놓고 비교 기준을 정해 주세요. 수정한 뒤 같은 기준으로 다시 물어볼 수 있습니다.

> “왼쪽과 오른쪽 중 제목이 먼저 눈에 들어오는 쪽은 어디야? 글자 크기와 주변 여백을 기준으로 설명해 줘.”

### 📐 설계도와 손그림으로 위치 설명하기

도면에 이동 경로를 그리거나 부품에 번호를 붙이면 긴 설명 없이 같은 위치를 가리킬 수 있습니다.

> “1번 입구에서 2번 책상까지 빨간 선을 따라가면 어디가 가장 좁아 보여? 실제 폭을 확인하려면 어떤 치수를 봐야 해?”

> [!TIP]
> **보고 싶은 부분을 크게, 질문은 구체적으로.** 작은 글씨는 iPad에서 확대하고, 필요한 조건이나 범례도 함께 보여 주세요. SidePad는 현재 미러링된 화면만 보여 줍니다. 화면 밖의 페이지를 보려면 해당 부분으로 이동한 뒤 다시 물어보세요.

## 시작하기

iPad와 컴퓨터를 같은 공유기에 연결하세요. iPad에서는 내장 **화면 미러링** 기능을 사용합니다.

| 운영체제 | 설치 방법 |
| --- | --- |
| [Windows 10/11 x64](#windows) | ChatGPT Work에서 스킬을 설치하거나 [Windows용 ZIP](https://github.com/1st0Groom/SidePad/releases/download/v0.2.1/SidePad-0.2.1-Windows-x64.zip)을 받아 압축을 푸세요. |
| [macOS · Apple Silicon 및 Intel](#macos) | Homebrew로 필요한 도구를 설치한 뒤 터미널에서 수신기를 빌드하세요. |
| [Linux · Ubuntu 및 Debian](#linux) | Python 3.12 이상 환경에서 설치 스크립트를 실행하세요. |

### macOS

Apple Silicon은 macOS 14 이상, Intel은 macOS 11 이상용 PyAV 패키지를 사용합니다. [Homebrew](https://brew.sh/)와 Xcode 명령줄 도구가 설치된 Mac에서 터미널을 열고 다음 명령을 실행하세요. 명령줄 도구가 필요하면 `xcode-select --install`로 먼저 설치하세요.

```bash
brew install python@3.13 cmake openssl@3
git clone https://github.com/1st0Groom/SidePad.git
cd SidePad
PYTHON="$(brew --prefix python@3.13)/bin/python3.13" ./setup-posix.sh
./sidepad --open
```

로컬 네트워크 접근이나 수신 연결을 묻는 창이 뜨면 SidePad를 실행한 프로그램의 연결을 허용하세요. iPad 미러링 목록에서 **SidePad**를 선택합니다. Mac 자체의 AirPlay 수신 기능과 충돌하는 경우 [시스템 설정의 AirPlay 수신 모드](https://support.apple.com/ko-kr/guide/mac-help/-mchl6a407f99/mac)를 잠시 끄고 다시 실행해 보세요.

### Linux

Ubuntu 또는 Debian에서 터미널을 열고 아래 명령을 실행하세요. Python 3.12 이상과 PyAV 19.1.0 휠을 사용할 수 있는 환경이 필요합니다.

```bash
sudo apt install git build-essential libssl-dev python3-venv cmake xdg-utils
git clone https://github.com/1st0Groom/SidePad.git
cd SidePad
./setup-linux.sh
./sidepad --open
```

### macOS와 Linux에서 연결하기

설치 스크립트가 전용 Python 환경을 만들고 포함된 AirPlay 수신기를 빌드합니다. CMake가 없으면 전용 환경에 추가합니다. [SidePad 화면](http://127.0.0.1:18792/)을 열고 같은 공유기에 연결된 iPad에서 **제어 센터 → 화면 미러링 → SidePad**를 선택한 후 화면의 암호를 입력하세요. 화면 위에 마우스를 올리면 회전과 종료 버튼이 나타납니다.

- 다음 실행부터는 `./sidepad`만 입력하세요. 이미 켜져 있으면 같은 수신기를 사용합니다. `./sidepad --open`은 기본 브라우저도 엽니다.
- 여러 네트워크를 사용한다면 종료 후 `./sidepad --lan 192.168.0.10`처럼 PC의 Wi-Fi 또는 유선 IPv4 주소를 지정하세요. 시작 오류는 `./sidepad --foreground`로 확인할 수 있습니다.
- 기기 식별자와 페어링 키는 Mac에서 `~/Library/Application Support/SidePad/`, Linux에서 `${XDG_STATE_HOME:-~/.local/state}/sidepad/`에 보관합니다. 웹 화면은 이 컴퓨터의 127.0.0.1에서만 열립니다. AirPlay 연결에는 신뢰하는 개인 네트워크를 사용하세요.
- **ChatGPT Work 연동**은 설치 후 아래 명령으로 이 작업 폴더의 스킬을 등록하고 앱을 다시 열면 됩니다. 등록한 뒤에는 이 폴더를 같은 위치에 두세요.

```bash
skills_dir="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$skills_dir"
if [ ! -e "$skills_dir/sidepad" ] && [ ! -L "$skills_dir/sidepad" ]; then
    ln -s "$PWD/skills/sidepad" "$skills_dir/sidepad"
fi
```

개발 검증은 수신기를 종료하고 FFmpeg가 설치된 상태에서 `build/venv/bin/python test_posix.py`로 실행하세요. 임시 페어링 키와 테스트 영상을 사용해 수신기, 웹 화면과 종료 동작을 확인합니다.

### Windows

Windows PC에서 아래 내용을 복사해 **ChatGPT Work**에 보내세요.

```text
https://github.com/1st0Groom/SidePad/tree/main/skills/sidepad

이거 설치하고 실행해줘. 사용법도 알려줘.
```

처음 한 번은 ChatGPT가 SidePad를 설치하고 실행합니다. 오른쪽에 화면이 자동으로 열리지 않으면 실행 후 PC에서 [SidePad 화면 열기](http://127.0.0.1:18792/)를 누르세요.

PC와 iPad를 같은 공유기에 연결하고, iPad에서 **제어 센터 → 화면 미러링 → SidePad**를 선택하세요. 암호를 물어보면 PC에 뜬 네 자리 숫자를 입력하면 돼요.

화면이 보이면 **“필기 확인해 봐”**라고 물어보세요. 다음부터는 **“사이드패드 켜줘”**라고 한 뒤 iPad에서 미러링만 다시 연결하면 됩니다.

<details>
<summary>사용 환경</summary>

Windows 10/11 x64, Linux 또는 macOS 컴퓨터와 iPad를 같은 공유기에 연결하세요. PC에서는 로컬 스킬과 명령 실행, 내장 브라우저를 지원하는 ChatGPT Work가 필요합니다. iPad에 따로 설치할 앱은 없습니다.

</details>

## 자주 묻는 질문

<details>
<summary><strong>화면이 계속 보이면 ChatGPT도 계속 읽고 있나요?</strong></summary>

SidePad는 iPad에서 받은 화면을 PC에 실시간으로 보여 줍니다. 스킬은 사용자가 확인을 요청할 때 현재 화면을 한 번 읽습니다. SidePad 자체는 영상을 녹화하거나 Drive에 올리지 않습니다. ChatGPT에 보여 준 화면은 AI 분석에 사용되므로 민감한 자료나 알림은 미리 숨겨 주세요.

</details>

<details>
<summary><strong>Goodnotes 옆에 띄운 계산기가 PC에서는 안 보여요.</strong></summary>

Goodnotes의 **공유 및 내보내기 → 프레젠테이션 옵션**에서 보이는 범위를 바꿀 수 있습니다. 풀이만 보여 주려면 페이지 미러링을, 계산기까지 같이 보여 주려면 **전체 화면 미러링**을 선택하세요. [Goodnotes 공식 안내](https://support.goodnotes.com/hc/ko-kr/articles/7353727934223)

</details>

<details>
<summary><strong>별도 앱이나 API 키가 필요한가요?</strong></summary>

iPad에는 별도 앱을 설치할 필요가 없습니다. Linux와 macOS에서는 위 설치 명령으로 수신기를 빌드합니다. Windows에서는 첫 실행 때 스킬이 이 저장소의 수신기를 내려받아 파일을 검증하고 백그라운드에서 실행합니다. Windows용 패키지에는 Python과 영상 코덱이 들어 있으며, 별도 OpenAI API 키도 사용하지 않습니다. ChatGPT의 이용 조건과 사용 한도는 그대로 적용됩니다.

</details>

<details>
<summary><strong>스킬이 안 보이거나 연결이 안 되면 어떻게 하나요?</strong></summary>

- 새 대화에서 **$sidepad 사이드패드 켜줘**라고 요청하세요. Windows 실행 또는 방화벽 승인이 필요할 수 있습니다.
- iPad 목록에 SidePad가 없으면 PC와 같은 공유기에 연결됐는지 확인하세요. 게스트 Wi-Fi에서는 기기 검색이 제한될 수 있습니다.
- **Linux에서 SidePad를 선택한 뒤 암호 입력 전에 연결이 끊기면** 방화벽에서 TCP 7000 연결을 차단했는지 확인하세요. SidePad의 기본 수신 포트는 TCP 7000·7100과 UDP 6000·6001·7011입니다. 예외가 필요하면 사용 중인 네트워크에서 iPad의 IP 주소에만 허용하세요. IP 주소가 바뀌면 규칙도 갱신해야 합니다.
- [Windows용 ZIP](https://github.com/1st0Groom/SidePad/releases/tag/v0.2.1)을 직접 받아 압축을 풀고 **Setup-Skill.cmd**를 실행하는 방법도 있습니다. 스킬 없이 보려면 **SidePad.exe**를 실행하고 PC에서 [로컬 화면](http://127.0.0.1:18792/)을 여세요.

</details>

<details>
<summary><strong>화면을 돌리거나 공유를 끝내고 싶어요.</strong></summary>

PC 영상 위에서 마우스를 움직이면 회전과 종료 버튼이 나타납니다. iPad 제어 센터에서 **미러링 중단**을 선택하면 화면 공유가 끝납니다. PC 수신기까지 닫으려면 **수신기 종료**를 누르세요. 탭만 닫으면 수신기는 계속 실행됩니다.

</details>

---

**사용 전 참고**　현재 Windows 버전은 코드 서명 전 테스트 빌드입니다. 신뢰하는 개인 네트워크에서만 사용하세요. 웹 화면은 PC 로컬 주소에서 열리며 같은 PC의 다른 프로그램도 접근할 수 있습니다.

[스킬](skills/sidepad) · [Windows 다운로드](https://github.com/1st0Groom/SidePad/releases) · [문제 제보](https://github.com/1st0Groom/SidePad/issues) · [Windows 빌드 안내](portable/BUILD.md) · [라이선스](LICENSE) · [제3자 고지](licenses/)

SidePad는 [AirScreen](https://github.com/donerfolk/airscreen)의 UxPlay 기반 수신 코드를 활용한 독립 프로젝트입니다. Apple 또는 OpenAI의 공식 제품이 아닙니다.
