# 메서드와 상태 코드 관찰

| 요청 | 결과 | 해석 |
|---|---|---|
| GET /models | 200, [] | 초기 상태는 비어 있음 |
| POST /models 1회 | 201, location: /models/1 | 1번 생성 |
| 같은 POST 2회 | 201, location: /models/2 | 중복 생성, 멱등하지 않음 |
| PUT /models/1 1회 | 200, version 2.0 | 전체 교체 |
| 같은 PUT 2회 | 200, 같은 본문 | 최종 상태가 같음, 멱등 |
| DELETE /models/2 1회 | 204, 본문 없음 | 삭제 |
| 같은 DELETE 2회 | 404, model not found | 코드는 달라도 최종 상태가 같음, 멱등 |
| POST (version 누락) | 422, Field required | 본문 검증에서 거부 |

- 예측: 두 번째 DELETE는 404이고 DELETE는 여전히 멱등하다 → 일치
- 결론: 멱등성은 응답 코드가 아니라 서버의 최종 상태로 판단한다.
