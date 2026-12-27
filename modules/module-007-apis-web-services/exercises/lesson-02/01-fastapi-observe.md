# FastAPI 요청 처리 순서 관찰

| 요청 | 응답 | 서버 로그 |
|---|---|---|
| 정상 요청 | 200, {"labels":["positive","neutral"]} | [1] 의존성, [2] 핸들러 |
| top_k: 99 | 400, INVALID_PARAMETER | [1] 의존성만 |
| {bad (JSON 문법 오류) | 400, 1: JSON decode error | 없음 |

- 순서: 본문 수신·파싱 → 의존성 실행 → 본문 검증 → 핸들러 → response_model
- 핸들러가 반환한 model_path는 response_model에 없어 응답에서 걸러졌다.

## 고친 문제 1: JSON 문법 오류 메시지
- 원인: json_invalid 오류는 loc의 마지막 값이 필드 이름이 아니라 오류 위치(1)다.
- 수정: type이 json_invalid이면 INVALID_JSON과 별도 메시지를 반환한다.
- 수정 전후 모두 기존 테스트 4개가 통과해 버그를 잡지 못했으므로 회귀 테스트를 추가했다(5 passed).

## 고친 문제 2: 문서와 실제 응답의 불일치
- 원인: FastAPI가 422를 문서에 자동으로 추가하지만 앱은 검증 오류를 400으로 바꾼다.
- 수정: responses에 "4XX"를 선언하자 문서에 200과 4XX만 남았다.
