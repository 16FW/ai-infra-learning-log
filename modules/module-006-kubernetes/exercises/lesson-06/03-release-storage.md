# Lesson 6 Step C: 릴리스 기록 저장 위치

## 측정 조건
- 2026-11-29 14:45~14:46 (KST), 컨텍스트 kind-k8s-lab, 네임스페이스 lesson-06, 릴리스 hello-dev (리비전 3개)

## 관찰
- get secret (-n lesson-06): sh.helm.release.v1.hello-dev.v1 / .v2 / .v3, Type helm.sh/release.v1, DATA 1 (AGE 30s / 15s / 15s)
- Secret 개수 3개 = 리비전 개수 3개 (이름 끝의 v1~v3가 리비전 번호)
- describe secret v3: Labels modifiedAt=1795931121, name=hello-dev, owner=helm, status=deployed, version=3, Annotations <none>, Data release: 8788 bytes (값은 표시 안 됨)
- 값은 -o yaml로 열지 않음 (describe만 사용)

## 예측 vs 실제 (Q1)
- 예측: 릴리스 정보는 설치 네임스페이스의 Secret(sh.helm.release.v1.<이름>.v<리비전>)에 리비전마다 저장
- 실제: 일치 (서버 프로세스 없이 쿠버네티스 객체 Secret에 저장)

## 사실과 가설 구분
- 사실: 위 관찰 전부
- 해석: modifiedAt 값(1795931121)은 롤백 시각 14:45:21 KST와 맞음 (손계산이며 date -d @1795931121로 확인 가능). 리비전 2의 값이 helm get values --revision 2로 조회된 것은 값이 이 기록에 저장되어 있기 때문으로 읽음
- 가설(미검증): release 값은 인코딩/압축되어 있고 설치에 쓴 값이 들어 있을 수 있어, Secret 읽기 권한이 있으면 값이 보일 수 있다
