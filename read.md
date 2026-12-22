# Voice Caption 상세 사용 설명서 · v0.2.0

Windows 10/11 64비트에서 게임·디스코드 소리를 CPU로 인식하고 번역 자막을 띄우는 개인용 **개발 프로토타입**입니다. GPU와 Python 별도 설치 없이 사용할 수 있도록 Windows 실행 파일을 구성했습니다. GitHub Actions의 Windows Server 2022에서 [2026-12-23 EXE 빌드](https://github.com/QmdQkdQHd/voice-caption/actions/runs/51194355785)가 인터넷을 끊고 번역하는 검사까지 통과했습니다. 온라인 번역은 실제 API 키로 아직 시험하지 않았습니다. 실제 Windows 10/11 PC의 오디오 캡처, 게임 플레이, OCR 및 Vanguard 호환성은 아직 검증하지 않았습니다.

문서 최종 검토일: **2026-12-23** · [첫 Windows 빌드 결과](https://github.com/QmdQkdQHd/voice-caption/actions/runs/43944802001)

## 문서 안내

코드를 모르는 사용자에게는 [친구용 사용 설명서](docs/친구용-사용설명서.md)를 전달하세요. 이 문서는 제작자와 빌드 담당자용 설명을 함께 담고 있습니다.


- 처음 사용한다면 **Windows에서 시작** 또는 아래 **실행 파일 ZIP으로 사용**을 읽으세요.
- 소스에서 실행 파일을 만들려면 **Windows 실행 파일 빌드**를 읽으세요.
- 음성이 안 나오거나 느리면 **설정값 해설**과 **문제 해결**을 확인하세요.
- 이 문서의 “지원 목표”는 실제 게임 검증 완료를 의미하지 않습니다.

## 사용 환경

| 항목 | 조건 및 상태 |
|---|---|
| 운영체제 | Windows 10/11 x64 대상. Windows Server 2022에서 첫 빌드·자동 검사 통과, 최근 빌드 실패. 실제 사용자 PC는 별도 확인 필요 |
| 그래픽카드 | 전용 GPU 불필요, CPU 실행으로 설정 |
| CPU·메모리 | 최소 성능과 메모리 요구량은 아직 실측하지 않음. 게임과 동시에 실행해 측정 필요 |
| 개발·빌드 Python | Python 3.11 64비트 권장 및 빌드 스크립트 요구 |
| 완성된 EXE 사용 | Python 별도 설치 불필요. 번들에서 라이브러리·VAD·자식 프로세스·UI 시작 검사 통과 |
| 인터넷 | 패키지 설치, 최초 모델 준비, 선택적 API 사용 시 필요 |
| OCR | 화자 이름 기능을 사용할 때만 Tesseract 및 언어 데이터 별도 설치 |
| 디스크 | 첫 검증 빌드 ZIP 약 366 MB(349 MiB). 압축 해제와 별도 모델 다운로드를 위한 추가 공간 필요. 빌드에 따라 크기 변동 |

## 구현된 범위

- WASAPI 출력 장치 루프백 또는 마이크 하나를 선택하여 캡처
- faster-whisper `tiny/base/small`, CPU `int8`, 음성 활동 감지
- Argos Translate 로컬 번역. 설치 가능한 경로가 있으면 중간 언어를 거치는 모델도 준비
- 온라인 번역: 본인 API 키로 Gemini 무료 등급, DeepL, Claude·GPT·Gemini 유료 API 중 하나와 모델을 선택. 기본값은 로컬
- 한도 소진·연결 실패 시 예비 번역(Gemini 무료 또는 DeepL), 로컬 번역 순서로 자동 전환
- 항상 위에 표시되는 자막 창: 이동, 크기, 폰트, 글자 크기·색, 배경 불투명도, 원문 표시, 유지 시간, 클릭 통과
- 설정은 `%LOCALAPPDATA%\VoiceCaption\settings.json`에 저장
- 실험적 화면 화자 인식: 지정 영역의 발화 표시 색상과 같은 행의 닉네임 OCR, 반복된 단일 이름만 표시
- 음량 기준으로 무음이 500ms 이어지면 구간 종료, 최대 길이로 연속 소리 제한
- 음성 인식과 번역을 별도 작업으로 실행, 대기열 제한 및 12초 넘게 늦어진 번역 폐기
- 최근 세 발화를 개별 유지 시간으로 표시하고 긴 문장은 더 오래 유지
- 음성 처리를 별도 프로세스에서 실행하여 중지 시 응답 없는 작업도 종료
- 실행 상태와 마지막 오류를 별도로 표시

## 실행 파일 ZIP으로 사용

제작자가 전달한 `VoiceCaption-0.2.0-windows-x64.zip`을 사용합니다. `source.zip`에는 실행 파일이 없습니다.

GitHub Releases에는 아직 올리지 않았습니다. GitHub에 로그인했다면 [Windows 빌드 목록](https://github.com/QmdQkdQHd/voice-caption/actions/workflows/windows-build.yml)에서 통과한 최근 빌드의 `VoiceCaption-windows-x64` 아티팩트를 받을 수 있습니다. 아티팩트는 30일 뒤 삭제됩니다. ZIP이 없다면 아래 **Windows에서 시작**을 따라 소스로 실행하거나 **Windows 실행 파일 빌드**를 따라 직접 만드세요.

1. ZIP을 원하는 폴더에 **전체 압축 해제**합니다.
2. `VoiceCaption/VoiceCaption.exe`를 실행합니다.
3. `_internal` 폴더는 삭제하거나 EXE와 분리하지 마세요. 동작에 필요한 Python 런타임과 DLL이 들어 있습니다.
4. 원문·번역 언어를 선택하고 **모델 준비**를 실행합니다.
5. 모델 준비 완료 후 `[PC 소리]` 출력 장치를 선택하고 **시작**을 누릅니다.
6. 모델 준비 중에는 완료 또는 오류 표시를 기다려 주세요. 다운로드 취소는 아직 없습니다.

서명되지 않은 개인용 빌드이며 설치 프로그램·자동 업데이트는 없습니다. 운영체제가 실행을 차단하면 출처와 빌드 결과를 확인하고 오류 내용을 조사하세요. 보안 프로그램을 끄는 방식으로 해결하지 마세요.

## Windows에서 시작

1. [Python 3.11 64비트](https://www.python.org/downloads/release/python-3119/)를 설치합니다. Python Launcher도 설치해야 `py -3.11` 명령을 사용할 수 있습니다.
2. 이 폴더를 Windows PC로 복사한 뒤 `install-windows.cmd`를 실행합니다. 인터넷 연결이 필요합니다.
3. `start-windows.cmd`를 실행합니다.
4. 원문·번역 언어와 음성 모델을 선택합니다. 기본값은 영어 → 한국어 / `tiny` / CPU 2스레드입니다.
5. **모델 준비**를 눌러 최초 모델을 다운로드합니다. 언어·모델을 바꾸면 다시 준비하세요. 다운로드 크기와 시간은 모델에 따라 다릅니다.
6. `[PC 소리]`에서 게임 또는 디스코드 소리가 실제로 나오는 장치를 선택합니다.
7. 자막 창 위치·크기를 맞춘 뒤 **게임 조작 모드**를 켜고 **시작**을 누릅니다.

수동 설치·실행:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m voice_caption.models --source en --target ko --model tiny
.\.venv\Scripts\python.exe -m voice_caption.app
```

모델 준비가 끝나면 기본 로컬 모드는 네트워크 없이 동작하도록 만들었습니다. [2026-12-23 빌드](https://github.com/QmdQkdQHd/voice-caption/actions/runs/51194355785)의 EXE 검사에서 인터넷을 끊은 상태의 인식과 번역을 확인했습니다. 음성 인식 모델은 시작 시 로컬 캐시에서만 불러오며, 모델 다운로드는 별도 버튼/명령으로 수행합니다. 번역 언어 쌍이 모델 목록에 없으면 준비 단계에서 오류를 표시합니다.

## 음성 및 성능

이 버전은 **앱별 캡처가 아닌 출력 장치별 캡처**입니다. 같은 장치의 음악·게임 효과음도 함께 들어옵니다. 게임 설정이 허용한다면 팀 음성/디스코드를 별도 출력 장치로 보내고 그 장치를 선택하세요. 음성만 완벽하게 분리하는 기능은 없습니다. 마이크와 PC 소리의 동시 캡처는 아직 지원하지 않습니다.

소리가 시작되면 앞부분 200ms를 포함해 수집하고, 기본 500ms의 무음이 이어지면 인식합니다. 기본 무음 기준은 -42dBFS이며 UI에서 조정할 수 있습니다. 이 분할은 음량 기준이고, 실제 음성 여부는 인식 엔진의 VAD가 추가 판단합니다. 효과음·음악이 계속되면 무음 종료를 감지하지 못할 수 있어 기본 최대 3초에서 강제로 나눕니다. 최대 길이 경계의 단어 잘림은 아직 남아 있습니다. 진정한 토큰 단위 스트리밍은 아니며 전체 지연에는 수집·인식·번역 시간이 포함됩니다. `tiny`로 시작하고 정확도가 부족하면 `base`를 시도하세요. GPU 없이 동작하는 설계가 모든 CPU에서 낮은 지연을 보장하지는 않습니다. 게임과의 CPU 경합 및 번역 엔진의 추가 스레드 사용을 실제 PC에서 확인해야 합니다.

자막은 최근 세 발화를 유지합니다. 각 발화는 설정한 최소 유지 시간과 문장 길이에 따른 읽기 시간 중 긴 값을 사용하며, 네 번째 발화가 도착하면 가장 오래된 발화가 빠집니다. 작은 창에서는 최신 자막으로 자동 스크롤합니다. 이전 자막을 읽으려면 클릭 통과를 해제하고 스크롤하거나 창을 키우세요. 이동은 자막 창 테두리 또는 하단 안내 영역을 드래그합니다. 입력 장치가 분리되면 캡처를 중단하고 오류를 표시합니다. 장치를 다시 연결한 후 목록을 새로고침하세요.

## 화자 이름: 실험적 기능

화면 화자 인식은 기본적으로 꺼져 있습니다. 앱 내부 데이터나 게임 메모리에 접근하지 않으며 화면의 보이는 픽셀만 읽습니다. Discord나 VALORANT에 맞춘 검증된 프리셋은 아직 없습니다.

1. [Tesseract](https://tesseract-ocr.github.io/tessdoc/Installation.html)를 별도로 설치합니다. 한국어 이름에는 `kor` 언어 데이터도 설치합니다.
2. 화면 화자 인식 설정에 실행 파일 경로(또는 PATH에 등록), OCR 언어(`eng` 또는 `eng+kor`)를 입력합니다.
3. 닉네임과 발화 표시만 포함하는 작은 사각형을 **실제 화면 픽셀** 기준 `왼쪽,위,너비,높이`로 입력합니다. 다중 모니터의 음수 좌표도 가능합니다. 화면 배율·창 위치가 바뀌면 다시 설정해야 합니다.
4. 말하는 사람의 테두리/아이콘 색을 `#RRGGBB`로 지정합니다. 기본 색은 초록색 예시이며 모든 앱에 맞지 않습니다.
5. 발화 표시가 있는 행 주변 글자를 읽어 오디오 시각과 비교합니다. 동일 이름이 두 번 이상 관측되었을 때만 `이름 (화면 추정)`을 붙입니다.

동시 발화, 닉네임 변경, OCR 실패, 충분하지 않은 관측은 `화자 미확인`으로 처리합니다. 다만 화면 기반 추정이라 오인식·잘못된 연결 가능성은 남습니다. 이름을 읽을 수 없는 게임, 가려진 Discord 창, 발화 표시와 닉네임이 다른 행에 있는 레이아웃에는 이 방식이 맞지 않습니다. 이 경우 화자 인식을 끄고 번역만 사용하세요. OCR 설치 오류가 발생해도 음성 번역은 계속됩니다.

## 온라인 번역과 자동 전환

UI의 **번역 방식**에서 서비스를, **번역 모델**에서 모델을 고르고 **API 키**에 본인 키를 붙여넣습니다. 키는 서비스마다 하나씩 Windows 자격 증명 관리자에 `VoiceCaption/<서비스>` 이름으로 저장하며, 칸을 비우면 삭제합니다. 설정 파일에는 저장하지 않습니다.

| 번역 방식 | 비용 | 모델 (첫 번째가 기본값) |
|---|---|---|
| 로컬 | 무료. 키와 인터넷이 필요 없지만 품질이 낮음 | Argos Translate |
| Gemini 무료 | 무료. 하루 한도가 있고 매일 다시 채워짐 | `gemini-helium`, `gemini-3.5-flash-lite` |
| DeepL | 가입하면 100만 자 무료. 다시 채워지지 않음 | 품질 우선, 빠름 |
| Claude | 유료 | `claude-opus-5-6`, `claude-sonnet-5-6`, `claude-haiku-5-5` |
| GPT | 유료 | `gpt-6.3-astra`, `gpt-6.2-sol`, `gpt-6-luna` |
| Gemini | 유료 | `gemini-4-carbon`, `gemini-helium`, `gemini-3.5-flash-lite` |

무료 조건은 2026년 12월 기준입니다. **Gemini 무료**에는 결제를 연결하지 않은 프로젝트의 키를 넣어야 합니다. 결제를 연결한 프로젝트의 키를 넣으면 요금이 나옵니다. 무료 한도는 [Google AI Studio](https://aistudio.google.com/rate-limit)에서 확인합니다. DeepL 조건은 [DeepL API 요금제 안내](https://support.deepl.com/hc/en-us/articles/360021200939-DeepL-API-plans)를 참고하세요.

자동 전환은 다음 순서로 동작합니다.

1. 선택한 서비스가 한도 소진, 잔액 부족, 키 오류, 연결 실패, 8초 무응답 중 하나로 막히면 그 문장부터 **막히면 쓸 예비 번역**을 사용합니다.
2. 예비 번역도 막히거나 고르지 않았으면 로컬 번역을 사용합니다. 로컬 번역을 쓰려면 **모델 준비**를 해 두어야 합니다.
3. 막힌 서비스는 1분 동안 건너뛰고 그 뒤 다시 시도합니다. 한도가 다시 채워지면 원래 서비스로 돌아옵니다. 그동안 상태 줄에 이유를 보여 줍니다.

- 전송하는 내용은 인식한 문장과 바로 앞 대화 최대 6줄입니다. DeepL에는 앞 대화의 원문만, 나머지 서비스에는 원문과 번역을 보냅니다. 원본 음성과 화면은 보내지 않습니다.
- 전송한 내용의 보관과 활용은 각 서비스의 약관을 따릅니다. Gemini 무료 등급에서는 입력 내용이 제품 개선에 쓰일 수 있습니다.
- 모델 목록과 요청 형식은 `voice_caption/online.py`에 있습니다. 실제 키로 번역 품질과 지연을 비교한 결과는 아직 없습니다.
- 온라인 번역은 음성 인식의 CPU 부하를 줄이지 않습니다. 모든 번역이 실패하면 원문과 번역 실패 표시를 보여 주고, 오류는 “오류 지우기”를 누를 때까지 남습니다. 번역 대기는 음성 인식을 막지 않으며, 구간 종료 후 12초가 지난 요청과 결과는 버립니다.

중지를 누르면 새 자막을 받지 않고 음성 처리 프로세스에 종료를 요청합니다. 약 1.5초 내 정상 종료하지 않으면 해당 프로세스를 종료합니다. 모델 다운로드는 이 중지 기능의 대상이 아니며 완료까지 기다려야 합니다.

## 게임 사용과 데이터

테두리 없는 창 모드로 먼저 테스트하세요. 독점 전체 화면에서는 자막이 가려질 수 있습니다. 게임이 자막 위로 다시 올라오는지, 클릭 통과가 작동하는지 확인해야 합니다. Vanguard 호환성이나 제재 가능성에 대한 보장은 없습니다. 게임 프로세스 주입·메모리 접근·입력 자동화는 구현하지 않습니다.

음성·화면·대화 기록은 디스크에 저장하지 않습니다. 처리를 위한 짧은 버퍼만 메모리에 유지합니다. 화면 화자 이름도 메모리에만 유지합니다. 지인과 사용 시 음성 인식과 선택적 외부 텍스트 전송 여부를 알려 주세요.

소스는 [공개 GitHub 저장소](https://github.com/QmdQkdQHd/voice-caption)에서 관리합니다. `.gitignore`가 가상 환경·모델·키 파일·`release/` 산출물을 제외합니다. 의존 패키지와 모델의 라이선스는 각각 별도입니다. GitHub Actions에서 만든 Windows ZIP은 30일 뒤 삭제되며, 공개 Release는 아직 발행하지 않았습니다.

## 개발 검증

```powershell
python -m unittest discover -s tests -v
python -m compileall -q voice_caption tests
python -m voice_caption.app --smoke-test
```

상세 검증 범위와 남은 작업은 [docs/VALIDATION.md](docs/VALIDATION.md)를 확인하세요.

## 기술 자료

- [faster-whisper CPU int8](https://github.com/SYSTRAN/faster-whisper)
- [Argos Translate 및 언어 모델](https://argos-translate.readthedocs.io/en/stable/)
- [SoundCard / WASAPI 및 알려진 제약](https://soundcard.readthedocs.io/en/stable/)
- [Claude Messages API](https://platform.claude.com/docs/en/build-with-claude/working-with-messages)
- [OpenAI Responses API](https://developers.openai.com/api/reference/resources/responses/methods/create)
- [Gemini generateContent API](https://ai.google.dev/gemini-api/docs/generate-content/text-generation)
- [DeepL 텍스트 번역 API](https://developers.deepl.com/api-reference/translate/request-translation)


## 설정값 해설

| 설정 | 기본값 | 조정 방법 |
|---|---|---|
| 원문 → 번역 언어 | 영어 → 한국어 | 영어·한국어·일본어·중국어·스페인어·프랑스어·독일어를 UI에서 선택. 모델 경로가 있어야 사용 가능 |
| 음성 모델 | tiny | 낮은 CPU 부하부터 시험. base/small은 실제 정확도와 지연을 비교 후 선택 |
| 연속 소리 최대 길이 | 3초 | 2~8초. 너무 짧으면 단어가 잘릴 수 있고 길면 결과가 늦어질 수 있음 |
| 발화 종료 무음 길이 | 500ms | 200~1500ms. 짧게 설정하면 일찍 나누지만 문장 중간에 끊길 수 있음 |
| 무음 기준 | -42dBFS | -65~-15. -55처럼 낮추면 작은 소리도 감지하고, -30처럼 높이면 작은 소리는 무음으로 처리 |
| 음성 인식 CPU 스레드 | 2 | 1~8. 전체 앱 CPU 사용량의 상한은 아님. 번역·OCR도 CPU를 사용 |
| 글자 크기 | 26 | 12~72. 창을 작게 쓸 때는 줄이고 원문 표시를 끄는 방법도 있음 |
| 배경 불투명도 | 65% | 0은 배경 투명, 100은 불투명. 글자 불투명도와 별개 |
| 자막 최소 유지 | 8초 | 2~30초. 문장 길이에 따른 읽기 시간이 더 길면 연장. 네 번째 발화는 가장 오래된 발화를 밀어냄 |
| 자막 창 | 800×220 | 여러 발화를 동시에 읽으려면 높이를 늘리세요 |
| 번역 방식 | 로컬 | 로컬은 키 없이 무료. Gemini 무료와 DeepL은 키가 필요하고 무료 한도가 있음. Claude·GPT·Gemini는 유료 |
| 번역 모델 | 품질 우선 | 온라인 번역에서만 표시. 자막이 늦거나 요금이 부담되면 균형이나 빠른 모델로 변경 |
| 막히면 쓸 예비 번역 | 로컬 번역 | Gemini 무료나 DeepL을 고르면 예비 API 키도 필요. 번역 방식이 로컬이면 표시하지 않음 |
| 화면 화자 인식 | 꺼짐 | 사용자가 지정한 영역·발화 표시 색상에 의존하는 실험적 기능 |

자막 스타일은 즉시 반영됩니다. 음성·언어·OCR 설정은 실행 중 변경할 수 없으며 중지 후 바꿉니다. 글자 색과 폰트는 선택한 PC에 설치된 항목을 사용합니다.

## Windows 실행 파일 빌드

### 빠른 빌드

1. 소스 ZIP을 Windows 10/11 x64 PC에 압축 해제합니다.
2. Python 3.11 x64와 Python Launcher를 설치합니다.
3. `build-windows.cmd`를 실행합니다.
4. CPU용 PyTorch 및 프로젝트 의존성을 인터넷에서 설치합니다. 최초 빌드는 다운로드가 오래 걸릴 수 있습니다.
5. 단위 테스트 → PyInstaller 빌드 → 번들 자체 검사 → GUI 시작 검사 순서로 실행합니다.
6. 모든 단계가 성공해야 `release/VoiceCaption-0.2.0-windows-x64.zip`과 SHA-256 파일을 생성합니다.

오류가 나면 ZIP을 완성된 배포본으로 취급하지 말고 실패한 단계부터 확인하세요. 이전 빌드에서 만들어진 ZIP은 새 빌드 실패 시 그대로 남을 수 있으므로 파일 시간과 결과 메시지도 확인하세요.

### 수동 빌드

```powershell
py -3.11 -m venv .venv-build
.\.venv-build\Scripts\python.exe -m pip install --upgrade pip
.\.venv-build\Scripts\python.exe -m pip install torch --index-url https://download.pytorch.org/whl/cpu
.\.venv-build\Scripts\python.exe -m pip install -e . "pyinstaller>=6.11,<7"
.\.venv-build\Scripts\python.exe scripts\build_windows.py
```

빌드는 `.venv-build`라는 별도 환경을 사용합니다. 이미 설치된 개발 환경을 변경하지 않습니다. CPU용 PyTorch를 사용해 불필요한 CUDA 구성요소 포함을 줄입니다. 의존성 범위는 아직 완전히 잠기지 않았으며 성공한 빌드의 설치 목록을 `build-dependencies.txt`에 남깁니다. 같은 날짜라도 패키지 업데이트에 따라 빌드 결과가 달라질 수 있습니다.

### 빌드 결과 구조

```text
release/
  VoiceCaption-0.2.0-windows-x64.zip
  VoiceCaption-0.2.0-windows-x64.zip.sha256

dist/VoiceCaption/
  VoiceCaption.exe
  사용설명서.html
  _internal/
  README.md
  read.md
  docs/
  self-test.json
  build-dependencies.txt
```

문제를 진단하기 쉬운 폴더형(onedir) 패키지를 사용합니다. ZIP 전체를 지인에게 전달하며 EXE만 따로 전달하면 안 됩니다. 이 스크립트는 GitHub 업로드, 릴리스 발행, 코드 서명을 수행하지 않습니다.

### 번들 자체 검사 범위

`VoiceCaption.exe --self-test-report self-test.json`은 별도 자식 프로세스를 시작해 주요 라이브러리 로딩, 포함된 VAD 모델 로딩, 프로세스 간 결과 전달을 검사합니다. 음성·화면 캡처나 번역 모델 다운로드는 하지 않습니다. 검사 결과 JSON의 `ok`가 `true`여야 통과입니다. `--smoke-test`는 UI를 잠깐 띄운 뒤 종료합니다. 이 검사가 실제 게임에서의 동작을 보장하지는 않습니다.

PyInstaller는 플랫폼별 빌드 도구입니다. Windows용 EXE를 만들려면 Windows에서 실행해야 합니다. [공식 문서](https://pyinstaller.org/en/stable/)

별도 `packaging/launcher.py`에서 GUI를 불러오기 전에 `multiprocessing.freeze_support()`를 호출합니다. 이는 패키징된 실행 파일에서 자식 프로세스가 앱 창을 반복해서 여는 문제를 방지하기 위한 구성입니다. [공식 multiprocessing 안내](https://pyinstaller.org/en/stable/common-issues-and-pitfalls.html#multi-processing)

## 소스 ZIP 만들기

Python 3.11 이상에서 다음을 실행합니다. 운영체제와 관계없이 가능합니다.

```powershell
python scripts/package_source.py
```

`release/VoiceCaption-0.2.0-source.zip`과 SHA-256 파일을 만듭니다. 지정된 소스·문서·테스트·스크립트만 포함하며 가상 환경, API 키 파일, 사용자 설정, 음성 기록, 다운로드 모델, 이전 빌드는 포함하지 않습니다.

Windows에서 해시 확인:

```powershell
Get-FileHash .\release\VoiceCaption-0.2.0-source.zip -Algorithm SHA256
```

결과를 같은 이름의 `.zip.sha256` 파일과 비교합니다. 해시는 파일 변조나 전송 오류 확인용이며 출처를 인증하는 전자 서명은 아닙니다.

## 데이터 위치와 삭제

| 종류 | 위치/처리 |
|---|---|
| 사용자 설정 | `%LOCALAPPDATA%\VoiceCaption\settings.json` |
| 음성 인식 모델 | faster-whisper / Hugging Face의 사용자 캐시. 라이브러리 환경 변수에 따라 달라짐 |
| 번역 모델 | Argos Translate의 사용자 데이터 경로. 환경 변수에 따라 달라짐 |
| API 키 | Windows 자격 증명 관리자의 `VoiceCaption/<서비스>`. 앱의 API 키 칸을 비우면 삭제 |
| 음성·스크린샷·자막 기록 | 앱은 파일로 저장하지 않음 |
| 빌드 자체 검사 | 배포 폴더의 `self-test.json`: 라이브러리 검사 결과와 OS 정보 |

설정을 초기화하려면 앱을 종료하고 `settings.json`을 다른 이름으로 옮긴 뒤 다시 실행하세요. 프로그램 폴더 삭제만으로 모델 캐시까지 삭제되지는 않습니다. 모델 캐시는 다른 앱도 사용할 수 있으므로 실제 위치와 사용 여부를 확인한 뒤 삭제하세요.

키를 README, 소스, 배포 ZIP에 넣지 마세요. 지인은 본인의 키를 별도로 설정합니다.

## 문제 해결

| 증상 | 확인할 내용 |
|---|---|
| `py` 또는 Python 3.11을 찾지 못함 | Python Launcher와 64비트 Python 3.11 설치 여부 확인 |
| 설치·빌드 중 다운로드 실패 | 네트워크, 프록시, 저장 공간, 패키지 설치 오류 확인. 실패 메시지를 보존 |
| EXE에서 DLL/모듈 누락 오류 | `_internal`을 포함해 압축을 전부 풀었는지 확인. `self-test.json` 및 빌드 경고 확인 |
| 모델이 없다는 오류 | 선택한 언어 방향·음성 모델로 **모델 준비**를 다시 실행 |
| 번역 경로를 찾지 못함 | 해당 언어 방향의 로컬 모델이 제공되는지 확인. 다른 지원 언어 방향 시험 |
| PC 소리가 인식되지 않음 | 실제 출력 장치와 `[PC 소리]` 선택이 같은지, 음소거 여부 확인 |
| 총소리·음악이 인식됨 | 같은 출력 장치의 소리가 모두 들어오는 구조. 가능한 경우 음성 출력 장치를 분리 |
| 작은 목소리가 잘림 | 무음 기준을 낮추거나 무음 길이를 늘려 시험 |
| 반응이 느림 | tiny 모델, OCR 끄기, 원문 언어 고정, 효과음 분리 후 재측정. API는 음성 인식 속도를 개선하지 않음 |
| 자막이 너무 빨리 사라짐 | 최소 유지 시간을 늘리고 창 높이를 조정. 세 개를 넘는 발화는 오래된 순으로 제거 |
| 자막 창을 클릭/이동할 수 없음 | 설정 창에서 **게임 조작 모드** 해제 후 테두리 드래그 |
| 게임 위에 자막이 안 보임 | 테두리 없는 창 모드에서 먼저 확인. 독점 전체 화면 동작은 미검증 |
| 화자가 계속 미확인 | Tesseract 경로·언어 데이터·영역 좌표·발화 표시 색, 닉네임 노출 여부 확인 |
| OCR timeout/설치 오류 | 음성 번역은 계속될 수 있음. OCR을 끄고 기본 번역부터 확인 |
| 상태 줄에 `(Claude: 사용 한도나 잔액을 확인하세요)` 등이 나옴 | 표시된 서비스의 API 키, 잔액·한도, 인터넷 연결 확인. 해결 전까지 예비 번역이나 로컬 번역으로 표시하고 1분마다 다시 시도 |
| 중지 후 오류가 남음 | 마지막 오류를 보존하는 동작. 필요하면 **오류 지우기** 클릭 |
| 종료가 안 됨 | 모델 다운로드 중인지 확인. 음성 작업 중지는 프로세스 종료로 처리하지만 다운로드 취소는 미구현 |

## 지인에게 전달하기 전 확인

- Python이 없는 별도 Windows PC에서 ZIP을 풀고 실행합니다.
- 최초 모델 준비 후 인터넷을 끊고 로컬 번역을 확인합니다.
- 게임을 실행한 상태에서 지연, CPU 사용량, FPS 영향을 기록합니다.
- 자막 클릭 통과, 숨김, 중지·재시작, 장치 분리를 확인합니다.
- OCR은 게임/디스코드 화면별로 직접 검증하고 미검증 상태를 알려 줍니다.
- 개인 음성을 처리한다는 점과 API 사용 시 텍스트 전송 여부를 알려 줍니다.

## GitHub와 라이선스

이 프로젝트는 공개 저장소에 있지만 아직 사용자 코드의 공개 라이선스를 지정하지 않았습니다. 재사용·배포 조건을 명확히 하려면 원하는 라이선스를 별도로 결정해야 합니다. 의존 라이브러리와 모델은 각자의 라이선스를 따릅니다. 지인에게 바이너리를 전달할 경우에도 해당 구성요소의 라이선스·고지 조건을 확인하세요. `build-dependencies.txt`는 구성 목록이며 라이선스 검토를 대체하지 않습니다.

## 현재 미구현·미검증 항목

- Windows Server 2022에서 EXE 빌드와 자동 검사는 완료. 실제 Windows 10/11 사용자 PC의 오디오·게임 동작 검증은 남아 있음
- 발로란트/Vanguard 호환성 검증
- 앱별 오디오 캡처, 마이크·PC 소리 동시 캡처
- 학습 기반 실시간 발화 구간 분할과 최대 길이 경계 보정
- 화면 영역 드래그 선택, 자동 색상 선택, 검증된 게임 프리셋
- 전역 단축키, 트레이, 프로필 여러 개, 자동 업데이트
- 모델 다운로드 취소, 설치 진행률 세분화

검증 기록은 [docs/VALIDATION.md](docs/VALIDATION.md)에 구분해서 기록합니다.
