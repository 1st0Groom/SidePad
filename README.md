# PadView

**iPad로 필기하고 ChatGPT Work 오른쪽에서 같은 화면을 확인하세요.** iPad의 기본 AirPlay 화면 미러링을 사용합니다.

## 처음 한 번

Windows PC의 ChatGPT Work에 아래 한 줄을 보내세요.

> https://github.com/1st0Groom/PadView/tree/main/skills/padview 이 스킬 설치하고 패드뷰 켜줘.

다음부터는 **“패드뷰 켜줘”**라고 요청하세요. 첫 실행 때 스킬이 필요한 수신기를 내려받고 해시를 검증합니다. ZIP을 직접 풀거나 Python을 따로 설치할 필요가 없습니다.

## 사용하기

1. PC와 iPad를 같은 공유기에 연결하세요.
2. iPad 제어 센터 → **화면 미러링 → PadView**를 선택하세요. 암호는 오른쪽 탭에 표시된 네 자리 숫자입니다.
3. **“필기 확인해봐”**라고 요청하면 현재 화면을 확인합니다.

Windows 10/11 x64와 로컬 스킬, Windows 명령 실행 및 내장 브라우저를 지원하는 Work 환경이 필요합니다. 실행이나 Windows 방화벽 승인이 필요할 수 있습니다. 새 스킬을 인식하지 못하면 새 대화에서 **$padview 패드뷰 켜줘**를 사용하세요.

[스킬 바로가기](https://github.com/1st0Groom/PadView/tree/main/skills/padview) · [릴리스와 수동 설치 ZIP](https://github.com/1st0Groom/PadView/releases/tag/v0.1.0)

## 설치를 요청받은 에이전트

사용자가 설치를 요청하면 GitHub 스킬 설치 도구로 [skills/padview](skills/padview) 폴더를 설치합니다. 설치와 실행을 함께 요청받으면 [SKILL.md](skills/padview/SKILL.md)를 읽고 같은 대화에서 수신기를 실행한 뒤 [오른쪽 내장 탭](http://127.0.0.1:18792/)을 엽니다. 이미 설치된 스킬은 재사용합니다. 수동 설치와 소스 빌드는 필요하지 않습니다.

코드 서명 전 테스트 빌드입니다. 신뢰하는 개인 네트워크에서만 사용하세요.

## 직접 설치 및 사용

ZIP을 보관할 위치에 풀고 **Setup-Skill.cmd**를 한 번 실행하세요. 수동 설치 폴더를 이동하면 다시 등록합니다. 스킬 없이 사용하려면 **PadView.exe**를 실행하고 이 PC에서 [로컬 화면](http://127.0.0.1:18792/)을 여세요.

- 화면 회전이나 종료 버튼은 영상 위에서 마우스를 움직이면 나타납니다. 탭을 닫아도 서버는 남습니다. 사용 후 **수신기 종료**를 누르세요.
- Goodnotes에서 다른 앱도 보려면 공유 및 내보내기 → 프레젠테이션 옵션 → 전체 화면 미러링을 선택하세요.
- 영상은 PC 메모리에서 처리합니다. 별도의 녹화나 Drive 업로드는 없습니다. ChatGPT에 확인을 요청한 화면은 AI 분석에 사용됩니다. 알림과 민감한 자료를 숨기세요.
- 웹 서버는 PC의 루프백 주소에서만 열립니다. 같은 PC의 다른 프로그램도 접근할 수 있습니다. AirPlay 수신은 Windows 방화벽 설정에 따르며 한 대의 iPad만 허용하도록 제한하지 않습니다.

## 파일 위치와 제거

스킬이 내려받은 수신기 위치는 `%LOCALAPPDATA%\PadView\releases\0.1.0`입니다. 실행 시 같은 PadView 폴더에 내장 런타임을 풉니다. 스킬은 `%CODEX_HOME%\skills\padview`에 등록하며 기본 경로는 `%USERPROFILE%\.codex\skills\padview`입니다. 부팅 시 자동 시작이나 방화벽 변경을 설치 스크립트에서 수행하지 않습니다.

제거하려면 수신기를 종료하고 해당 PadView 폴더와 padview 스킬 폴더를 삭제하세요. 수동 설치 시 직접 압축을 푼 폴더도 삭제합니다. 기존 AirScreen과 공유할 수 있는 페어링 키는 별도로 유지됩니다.

## 개발과 라이선스

[빌드 안내](portable/BUILD.md) · [스킬](distribution/padview/SKILL.md) · [GPLv3](LICENSE) · [원본 및 변경 사항](native/NOTICE) · [제3자 고지](licenses/) · [영상 라이브러리 소스](licenses/FFmpeg-sources.md)

PadView는 [AirScreen v1.1.0](https://github.com/donerfolk/airscreen/tree/v1.1.0)의 UxPlay 기반 수신 코드를 수정한 독립 프로젝트입니다. 별도 수신 창을 제거하고 영상 콜백, 로컬 웹 뷰어, 휴대용 런타임과 스킬을 추가했습니다. Apple 또는 OpenAI의 공식 제품이 아닙니다.

