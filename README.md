# Voice Caption · v0.2.0

**한국어** | [日本語](./README.ja.md)

게임이나 디스코드에서 들리는 음성을 인식해 번역 자막을 화면 위에 띄우는 개인용 데스크톱 앱입니다. **Windows 10/11 x64용 개발 프로토타입**입니다. 음성 인식은 CPU로 처리하므로 GPU가 필요 없고, 실행 파일에는 Python을 포함한 실행 환경이 들어 있습니다.

**2026-12-23 Windows 빌드는 인터넷을 끊고 번역하는 검사까지 자동 검사를 모두 통과했습니다.** 검사 환경은 GitHub Actions의 Windows Server 2022입니다. 온라인 번역은 실제 API 키로 아직 시험하지 않았습니다. 실제 Windows 10/11 PC에서의 녹음, 디스코드나 발로란트를 쓰는 중의 동작, 화면 속 화자 이름 인식은 아직 확인하지 않았습니다.

**[처음 사용하는 분을 위한 사용설명서](docs/친구용-사용설명서.md)**

[더블클릭해서 읽는 HTML 설명서](docs/친구용-사용설명서.html) · [개발자용 설치·빌드 문서](read.md) · [검증 기록](docs/VALIDATION.md)

GitHub 저장소: [QmdQkdQHd/voice-caption](https://github.com/QmdQkdQHd/voice-caption)

## 실행 파일 받기

GitHub Releases에는 아직 올리지 않았습니다. 현재 사용할 수 있는 방법은 세 가지입니다.

- **GitHub Actions에서 받기**: [Windows 빌드 목록](https://github.com/QmdQkdQHd/voice-caption/actions/workflows/windows-build.yml)에서 초록색 체크가 붙은 최근 빌드를 열고, 아래쪽 **Artifacts**의 `VoiceCaption-windows-x64`를 받습니다. GitHub 로그인이 필요하고, 파일은 빌드 30일 뒤 삭제됩니다. 받은 ZIP 안에 실행용 ZIP이 한 번 더 들어 있습니다.
- **소스 코드로 실행하기**: Windows PC에 Python 3.11 64비트를 설치하고 `install-windows.cmd`와 `start-windows.cmd`를 차례로 실행합니다. 자세한 순서는 [read.md](read.md)의 "Windows에서 시작"에 있습니다. 실제 Windows 10/11 PC에서는 아직 확인하지 않은 방법입니다.
- **개발자에게 받은 ZIP으로 실행하기**: `VoiceCaption-0.2.0-windows-x64.zip`의 압축을 모두 풀고 `VoiceCaption` 폴더 안의 **`VoiceCaption.exe`**를 실행합니다. `_internal` 폴더도 함께 있어야 합니다.

언어 모델은 어느 방법이든 앱의 **모델 준비 (최초 다운로드)** 버튼으로 따로 내려받습니다. 첫 빌드의 ZIP 크기는 모델을 빼고 약 **366 MB(349 MiB)**였습니다. GitHub의 **Code → Download ZIP**이나 `source.zip`은 소스 코드이며 실행 파일은 들어 있지 않습니다.

## 파일 안내

| 파일 | 용도 |
|---|---|
| `release/VoiceCaption-0.2.0-windows-x64.zip` | Windows 실행용 ZIP |
| `release/VoiceCaption-0.2.0-source.zip` | 소스·문서·테스트·빌드 스크립트. EXE 없음 |
| `build-windows.cmd` | Windows에서 실행 파일을 다시 만드는 스크립트 |
| `install-windows.cmd` | Python 소스 실행용 환경 설치 |
| `start-windows.cmd` | 소스 버전 실행 |

`release/`의 ZIP은 Git에 올리지 않으므로 저장소를 내려받아도 들어 있지 않습니다.

## 주요 기능

- GPU 없이 CPU로 음성을 인식. 번역은 로컬(무료), Gemini 무료 등급, DeepL, 유료 API(Claude·GPT·Gemini) 중에서 선택. 한도를 다 쓰거나 연결이 끊기면 예비 번역으로 자동 전환
- 말이 멈추는 구간을 기준으로 음성을 나누고, 음성 인식과 번역을 별도 대기열에서 처리
- 최근 세 발화를 자막에 남기고, 문장 길이에 따라 표시 시간을 조절
- 자막의 위치·크기·글꼴·색상·배경 불투명도 조절, 자막 뒤의 창을 클릭할 수 있는 클릭 통과 설정
- 음성 처리를 별도 프로세스에서 실행하고, 중지하면 함께 종료. 오류는 따로 표시
- 지정한 화면 영역과 색상으로 화자 이름을 읽는 문자 인식(OCR). 아직 실험 단계

![자막 예시](docs/subtitle-preview.png)

## 처음 실행하기

1. 실행용 ZIP을 전체 압축 해제합니다.
2. `VoiceCaption.exe`를 실행합니다.
3. 원문·번역 언어를 선택하고 **모델 준비 (최초 다운로드)**를 누릅니다.
4. 실제로 듣는 헤드셋·스피커의 `[PC 소리]` 장치를 선택합니다.
5. 번역 품질을 높이려면 **번역 방식**에서 온라인 번역을 고르고 본인 API 키를 넣습니다. 돈을 내지 않으려면 **Gemini 무료**를 고릅니다. 키 없이 쓰려면 **로컬**로 둡니다.
6. **시작**을 누릅니다. 처음에는 화면 화자 인식을 꺼둡니다.

실행용 ZIP을 쓰면 Python 설치나 빌드가 필요 없습니다. 소스를 직접 실행하거나 수정하려면 [read.md](read.md)를 참고하세요.

## 알아둘 제한

소리는 앱별이 아니라 **출력 장치별**로 받아들이므로, 같은 장치에서 나는 효과음과 음악도 함께 인식됩니다. 화자 이름은 화면을 보고 추정하므로 틀릴 수 있습니다. PC별 번역 지연, 게임 성능에 주는 영향, Vanguard 호환성은 아직 확인하지 않았습니다. 단축키, 트레이 아이콘, 다운로드 취소는 아직 없습니다.

## 검증 상태

| 빌드 | 결과 |
|---|---|
| [첫 Windows 빌드](https://github.com/QmdQkdQHd/voice-caption/actions/runs/43944802001) | 통과. 자동 테스트 **18개**, EXE의 주요 라이브러리와 음성 구간 감지(VAD) 로딩, 자식 프로세스 통신, UI 시작 확인 |
| [2026-11-21 빌드](https://github.com/QmdQkdQHd/voice-caption/actions/runs/44886213795) | **실패.** 새로 추가한 인식·번역 검사에서 인터넷에 연결된 상태로는 인식과 번역이 모두 됐지만, 연결을 끊고 다시 실행하면 번역이 실패함 |
| [2026-12-23 빌드](https://github.com/QmdQkdQHd/voice-caption/actions/runs/51194355785) | 통과. 자동 테스트 **27개**, 인터넷을 끊은 상태의 인식·번역, API 키 저장 확인. 무료 번역 선택과 자동 전환은 이 빌드 뒤에 추가함 |

실제 음성 녹음이나 게임 플레이로 확인한 결과는 아닙니다. 첫 빌드의 세부 범위와 남은 확인 항목은 [검증 기록](docs/VALIDATION.md)에 있습니다.

개발 환경의 테스트 명령:

```powershell
python -m unittest discover -s tests -v
python -m compileall -q voice_caption tests scripts packaging
```

## 문서와 라이선스

사용 방법은 [사용설명서](docs/친구용-사용설명서.md)에, 설치·빌드 방법과 설정값 설명은 [상세 기술 문서](read.md)에 있습니다.

이 프로젝트 코드의 라이선스는 아직 정하지 않았습니다. 함께 쓰는 패키지와 모델에는 각각의 라이선스가 적용됩니다. 실행 파일은 코드 서명을 하지 않았고 GitHub Releases에도 공개하지 않았습니다.
