# ChatGPT 대화 내역을 대화별 Markdown으로 저장하기

아래 스크립트는 OpenAI ChatGPT의 데이터 내보내기(export) 파일(`conversations.json`)을 읽어서,
**대화별 Markdown 파일**로 저장합니다.

## 1) 준비

1. ChatGPT에서 데이터 내보내기(Export)를 받아 `conversations.json` 파일을 준비합니다.
2. 이 저장소에서 아래 명령을 실행합니다.

## 2) 실행

```bash
python export_chatgpt_to_markdown.py --input /path/to/conversations.json --output ./chat_md
```

실행이 끝나면 `./chat_md` 폴더에 아래처럼 파일이 생성됩니다.

- `0001_대화제목.md`
- `0002_대화제목.md`
- ...

## 3) 출력 형식

각 Markdown 파일에는 다음이 포함됩니다.

- 대화 제목
- 대화 ID / 생성 / 수정 시간
- 메시지별 역할(User/Assistant/System 등)
- 메시지 내용

## 참고

- 이 스크립트는 **ChatGPT Export JSON 형식**을 기준으로 작성되었습니다.
- JSON 구조가 다른 경우 일부 필드가 비어 보일 수 있습니다.
