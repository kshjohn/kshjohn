# 걷기용 단어 MP3 만들기

앱의 단어장(A1–B1 등)을 휴대폰 음악 앱으로 들을 수 있는 MP3로 만드는 도구입니다.
한 단어는 **폴란드어 ×2 → 한국어 뜻 → 폴란드어** 순서로 읽고, 단원이 바뀔 때 단원 제목을 읽어 줍니다.
트랙은 약 30분 단위로 끊습니다.

## 준비물

- Python 3 + `pip install piper-tts onnxruntime numpy`
- ffmpeg (libmp3lame 포함)
- Node + Playwright (단어 목록 추출용)
- 음성 모델 (오프라인 무료 음성, GitHub의 sherpa-onnx 릴리스에서 받음)
  - 폴란드어: `vits-piper-pl_PL-gosia-medium`
  - 한국어: `vits-mimic3-ko_KO-kss_low`

두 모델을 `tts/models/` 아래에 풀어 두고, 작업 폴더에서 실행합니다.

```bash
node export_words.js            # 앱에서 단어·뜻을 뽑아 tts/words.json 저장
python gen.py A1,A2,B1 30       # 레벨, 트랙 길이(분) → tts/out/*.mp3 + index.json
```

`ko.py`는 한국어 모델(mimic3 형식)을 Piper 대신 espeak-ng 발음 기호 → onnxruntime으로 직접 돌리는 부분입니다.
