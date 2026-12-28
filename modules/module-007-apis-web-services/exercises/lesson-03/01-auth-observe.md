# 인증과 인가 관찰

| 요청 | 결과 | 메시지 |
|---|---|---|
| 토큰 없이 predict | 401 | token is missing |
| 잘못된 API Key | 401 | API key is invalid |
| viewer predict | 200 | requested_by: viewer-client |
| viewer DELETE | 403 | admin role is required |
| role을 admin으로 위조한 토큰 DELETE | 401 | token is invalid |
| admin DELETE | 204 | 본문 없음 |
| 만료된 토큰 predict | 401 | token has expired |

- tamper.py는 비밀 키 없이 payload를 읽었다. payload는 암호화가 아니라 인코딩이다.
- 같은 DELETE라도 진짜 viewer 토큰은 403, 위조한 토큰은 401이다. 서명 검증이 역할 확인보다 먼저다.
- 8001이 발급한 토큰이 비밀 키가 같은 8002에서도 통했다.

## 고친 문제: exp가 없는 토큰이 통과함
- 증상: exp가 없는 admin 토큰의 DELETE가 204로 성공했다(테스트 assert 204 == 401 실패).
- 원인: PyJWT는 exp가 있을 때만 만료를 검사한다.
- 수정: jwt.decode에 options={"require": ["exp"]}를 추가했다(7 passed).
